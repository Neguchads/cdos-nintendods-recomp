from datetime import date
import json
from pathlib import Path
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import save_release_guard as guard


def manifest():
    return {'start': {'args': [v for kv in guard.FLAGS.items() for v in kv]},
            'saves': sorted(guard.RETAIN), 'config': [{'file': [{'path': guard.FLAGS['--runtime-settings-path']}]}]}


class ContractTests(unittest.TestCase):
    def test_manifest(self):
        guard.verify_manifest(manifest())

    def test_eeprom_contract(self):
        guard.verify_game_config({"game": {"save_type": "eeprom", "save_size": 8192}})
        with self.assertRaises(ValueError):
            guard.verify_game_config({"game": {"save_type": "eeprom", "save_size": 16384}})

    def test_every_path_change_rejected(self):
        for flag in guard.FLAGS:
            with self.subTest(flag=flag):
                m = manifest(); i = m['start']['args'].index(flag); m['start']['args'][i+1] = '{install}/changed'
                with self.assertRaises(ValueError): guard.verify_manifest(m)

    def test_removed_retention_and_duplicate_flag(self):
        m = manifest(); m['saves'].remove('{data}/saves/profiles')
        with self.assertRaises(ValueError): guard.verify_manifest(m)
        m = manifest(); m['start']['args'] += ['--save-path', '{data}/other.sav']
        with self.assertRaises(ValueError): guard.verify_manifest(m)

    @unittest.skipUnless((ROOT / 'recomplauncher.json').is_file(), 'runs after repository integration')
    def test_live_repository_manifest(self):
        guard.verify_manifest(json.loads((ROOT / 'recomplauncher.json').read_text(encoding='utf-8')))
        guard.verify_game_config(tomllib.loads((ROOT / 'game.toml').read_text(encoding='utf-8')))

    def receipt(self):
        return {'schema': 1, 'version': 'v1.4.2', 'commit': 'a'*40, 'archive_sha256': 'b'*64,
                'reviewer': 'synthetic reviewer', 'date': date.today().isoformat(), 'previous_release': 'v1.4.1',
                'checks': {c: {'result': 'pass', 'environment': 'fixture', 'procedure': 'fixture',
                                'observed': 'fixture', 'evidence': 'fixture'} for c in guard.CASES}}

    def test_exact_receipt(self):
        self.assertTrue(guard.verify_release_evidence(self.receipt(), 'v1.4.2', 'a'*40, 'b'*64))

    def test_stale_or_failed_evidence_blocked(self):
        for field, val in [('commit', 'c'*40), ('archive_sha256', 'c'*64), ('version', 'v1.4.3'), ('reviewer','')]:
            with self.subTest(field=field):
                r=self.receipt(); r[field]=val
                with self.assertRaises(ValueError): guard.verify_release_evidence(r, 'v1.4.2','a'*40,'b'*64)
        r=self.receipt(); r['checks']['profile_isolation']['result']='pending'
        with self.assertRaises(ValueError): guard.verify_release_evidence(r,'v1.4.2','a'*40,'b'*64)
        r=self.receipt(); del r['checks']['backup_restore_rollback']
        with self.assertRaises(ValueError): guard.verify_release_evidence(r,'v1.4.2','a'*40,'b'*64)


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.src, self.dst, self.back = [self.base / name for name in ('old','new','backups')]
        for p in (self.src,self.dst,self.back): p.mkdir()
        self.data=bytes((i*17+3)&255 for i in range(8192))
        self.put(self.src, 'saves/dos.sav', self.data)

    def put(self, root, rel, data):
        p=root/rel; p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(data); return p

    def test_backup_and_migrate(self):
        self.put(self.src,'saves/dos-settings.ini',b'config')
        self.put(self.src,'run/savestates/slot01.state',b'opaque state')
        res=guard.migrate_save(self.src,self.dst,self.back)
        snapshot=Path(res['backup']); self.assertEqual(res['status'],'copied')
        self.assertEqual((self.dst/'saves/dos.sav').read_bytes(),self.data)
        self.assertEqual((self.src/'saves/dos.sav').read_bytes(),self.data)
        self.assertEqual((snapshot/'run/savestates/slot01.state').read_bytes(),b'opaque state')
        self.assertFalse((self.dst/'run/savestates').exists())
        receipt=json.loads((snapshot/'COMPLETE.json').read_text()); self.assertEqual(len(receipt['files']),3)
        for f in receipt['files']: self.assertEqual(guard.digest((snapshot/f['path']).read_bytes()),f['sha256'])

    def test_conflict_does_not_overwrite(self):
        target=self.put(self.dst,'saves/dos.sav',b'X'*8192)
        with self.assertRaisesRegex(ValueError,'different destination'): guard.migrate_save(self.src,self.dst,self.back)
        self.assertEqual(target.read_bytes(),b'X'*8192); self.assertEqual(list(self.back.iterdir()),[])

    def test_same_save_idempotent(self):
        self.put(self.dst,'saves/dos.sav',self.data)
        self.assertEqual(guard.migrate_save(self.src,self.dst,self.back)['status'],'already_present')
        self.assertEqual(list(self.back.iterdir()),[])

    def test_wrong_size_preserved(self):
        old=self.put(self.src,'saves/dos.sav',b'bad')
        with self.assertRaises(ValueError): guard.migrate_save(self.src,self.dst,self.back)
        self.assertEqual(old.read_bytes(),b'bad'); self.assertFalse((self.dst/'saves/dos.sav').exists())

    def test_profile_isolation(self):
        rel='saves/profiles/mod-a/dos.sav'; self.put(self.src,rel,b'P'*8192)
        self.put(self.dst,'saves/dos.sav',b'O'*8192)
        guard.migrate_save(self.src,self.dst,self.back,rel)
        self.assertEqual((self.dst/rel).read_bytes(),b'P'*8192)
        self.assertEqual((self.dst/'saves/dos.sav').read_bytes(),b'O'*8192)

    def test_traversal_and_nested_root_rejected(self):
        with self.assertRaises(ValueError): guard.migrate_save(self.src,self.dst,self.back,'saves/../dos.sav')
        child=self.src/'child'; child.mkdir()
        with self.assertRaises(ValueError): guard.migrate_save(self.src,child,self.back)

    def test_symlink_rejected(self):
        link=self.src/'saves/linked'
        try: link.symlink_to(self.dst,target_is_directory=True)
        except OSError: self.skipTest('symlinks unavailable')
        with self.assertRaises(ValueError): guard.backup_tree(self.src,self.back)

    def test_no_replace_even_at_publication(self):
        p=self.put(self.dst,'saves/dos.sav',b'keep')
        with self.assertRaises(FileExistsError): guard.publish_new(p,self.data)
        self.assertEqual(p.read_bytes(),b'keep')
        self.assertFalse(list(p.parent.glob('.cdos-save-*')))

    def test_failed_backup_blocks_migration(self):
        with patch.object(guard,'backup_tree',side_effect=OSError('disk full')):
            with self.assertRaises(OSError): guard.migrate_save(self.src,self.dst,self.back)
        self.assertFalse((self.dst/'saves/dos.sav').exists())


if __name__ == '__main__': unittest.main()
