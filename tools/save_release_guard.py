"""CDOS release save compatibility contract and offline, non-overwriting migration."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import tomllib
from datetime import date

SIZE = 8192
FLAGS = {
    '--save-path': '{data}/saves/dos.sav',
    '--runtime-settings-path': '{data}/saves/dos-settings.ini',
    '--savestate-dir': '{data}/run/savestates',
    '--firmware-state-path': '{data}/run/firmware_state.bin',
    '--mod-data-dir': '{data}/mods',
}
RETAIN = {'{data}/saves/dos.sav', '{data}/saves/dos-settings.ini',
          '{data}/run/savestates', '{data}/saves/definitive',
          '{data}/saves/profiles', '{data}/saves/dos-cheats.json'}
CASES = ('previous_stable_battery_saves', 'oldest_supported_direct_upgrade',
         'standalone_same_folder', 'standalone_new_folder', 'launcher_update',
         'profile_isolation', 'invalid_save_preserved', 'savestate_safe_rejection',
         'backup_restore_rollback')


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def verify_manifest(manifest):
    """Fail closed on changes to stable storage paths, unless policy is reviewed."""
    args = manifest['start']['args']
    require(isinstance(args, list), 'invalid start.args')
    for flag, expected in FLAGS.items():
        require(args.count(flag) == 1, f'missing or duplicate {flag}')
        i = args.index(flag)
        require(i + 1 < len(args) and args[i + 1] == expected,
                f'changed persistent path: {flag}')
    require(RETAIN.issubset(set(manifest['saves'])), 'save retention declarations removed')
    require(all(isinstance(p, str) and p.startswith('{data}/') for p in manifest['saves']),
            'save declaration outside data directory')
    paths = [f['path'] for c in manifest['config'] for f in c['file']]
    require('{data}/saves/dos-settings.ini' in paths, 'persistent INI path changed')
    require(all(p.startswith('{data}/') for p in paths), 'config outside data directory')


def verify_game_config(config):
    """Protect the historical raw cartridge-save contract."""
    def find(node):
        if not isinstance(node, dict):
            return []
        here = [node] if "save_type" in node or "save_size" in node else []
        return here + [item for child in node.values() for item in find(child)]
    found = find(config)
    require(len(found) == 1 and found[0].get("save_type") == "eeprom" and
            found[0].get("save_size") == SIZE, "raw EEPROM contract changed")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def safe_root(path):
    p = Path(path).absolute()
    for part in (p, *p.parents):
        require(not part.is_symlink() and not getattr(part, 'is_junction', lambda: False)(),
                f'linked root is not supported: {part}')
    require(p.is_dir(), f'root must already exist: {p}')
    return p.resolve(strict=True)


def disjoint(a, b):
    require(a != b and a not in b.parents and b not in a.parents, 'roots must be separate')


def safe_path(root, relative):
    rel = Path(relative)
    require(not rel.is_absolute() and '..' not in rel.parts and bool(rel.parts), 'unsafe relative path')
    p = root
    for part in rel.parts:
        p = p / part
        require(not p.is_symlink() and not getattr(p, 'is_junction', lambda: False)(),
                f'linked path is not supported: {p}')
    require(p.resolve().is_relative_to(root), 'path escapes root')
    return p


def publish_new(path, data):
    """Atomic no-replace publication; fail if filesystem cannot support hard links."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix='.cdos-save-', dir=path.parent)
    temp = Path(name)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        require(digest(temp.read_bytes()) == digest(data), 'staged checksum mismatch')
        os.link(temp, path)  # atomic create-if-absent; NEVER replace an existing file
        require(digest(path.read_bytes()) == digest(data), 'published checksum mismatch')
    finally:
        temp.unlink(missing_ok=True)


def backup_tree(source, backup_parent):
    """Local backup of saves/config/profiles/states; no game files are uploaded."""
    source, backup_parent = safe_root(source), safe_root(backup_parent)
    disjoint(source, backup_parent)
    entries = []
    for rel in ('saves', 'run/savestates'):
        start = safe_path(source, rel)
        if not start.exists():
            continue
        require(start.is_dir(), f'not a directory: {start}')
        for p in sorted(start.rglob('*')):
            item = safe_path(source, p.relative_to(source))
            if item.is_dir():
                continue
            require(item.is_file(), f'not a regular file: {item}')
            entries.append((item.relative_to(source), item))
    require(bool(entries), 'no existing save data found')
    snapshot = Path(tempfile.mkdtemp(prefix='cdos-save-backup-', dir=backup_parent))
    records = []
    for rel, src in entries:
        data = src.read_bytes()
        publish_new(safe_path(snapshot, rel), data)
        require(src.read_bytes() == data, f'source changed during backup: {rel}')
        records.append({'path': rel.as_posix(), 'size': len(data), 'sha256': digest(data)})
    # COMPLETE is written last. A partial snapshot is never considered a backup.
    publish_new(snapshot / 'COMPLETE.json', json.dumps({'schema': 1, 'files': records}, indent=2).encode())
    return snapshot


def migrate_save(source, destination, backup_parent, relative='saves/dos.sav'):
    """Explicit, offline migration of one raw battery save into the same profile path."""
    source, destination, backup_parent = map(safe_root, (source, destination, backup_parent))
    for a, b in ((source, destination), (source, backup_parent), (destination, backup_parent)):
        disjoint(a, b)
    rel = Path(relative)
    parts = rel.parts
    valid = (parts == ('saves', 'dos.sav') or parts == ('saves', 'definitive', 'dos.sav') or
             (len(parts) == 4 and parts[:2] == ('saves', 'profiles') and parts[-1] == 'dos.sav' and
              re.fullmatch(r'[A-Za-z0-9_.-]+', parts[2]) and parts[2] not in ('.', '..')))
    require(valid, 'select an original, definitive or exact profile battery-save path')
    src, dst = safe_path(source, rel), safe_path(destination, rel)
    require(src.is_file(), 'source save does not exist')
    data = src.read_bytes()
    require(len(data) == SIZE, 'raw ACVE EEPROM must be exactly 8192 bytes; original preserved')
    if dst.exists():
        require(dst.is_file(), 'destination is not a regular file')
        require(dst.read_bytes() == data, 'different destination exists; nothing overwritten')
        return {'status': 'already_present', 'sha256': digest(data)}
    snapshot = backup_tree(source, backup_parent)
    require(safe_path(snapshot, rel).read_bytes() == data and src.read_bytes() == data,
            'source changed; migration stopped')
    publish_new(dst, data)
    return {'status': 'copied', 'backup': str(snapshot), 'sha256': digest(data)}


def verify_release_evidence(evidence, version, commit, sha256):
    """Require an exact-artifact human receipt; does not authenticate reviewer claims."""
    require(re.fullmatch(r'[0-9a-f]{40}', commit), 'invalid commit')
    require(re.fullmatch(r'[0-9a-f]{64}', sha256), 'invalid archive hash')
    require(evidence.get('schema') == 1 and evidence.get('version') == version and
            evidence.get('commit') == commit and evidence.get('archive_sha256') == sha256,
            'save QA evidence does not match the candidate artifact')
    reviewer = evidence.get('reviewer')
    require(isinstance(reviewer, str) and bool(reviewer.strip()), 'human reviewer required')
    when = date.fromisoformat(evidence['date'])
    require(when <= date.today(), 'future evidence date')
    require(isinstance(evidence.get('previous_release'), str) and
            re.fullmatch(r'v\d+\.\d+\.\d+', evidence['previous_release']), 'previous stable release required')
    checks = evidence['checks']
    require(isinstance(checks, dict) and set(checks) == set(CASES), 'incomplete save QA matrix')
    for name, row in checks.items():
        require(row.get('result') == 'pass' and all(isinstance(row.get(k), str) and row[k].strip()
                for k in ('environment', 'procedure', 'observed', 'evidence')), f'blocked QA: {name}')
    return True


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='cmd', required=True)
    m = sub.add_parser('check-manifest'); m.add_argument('manifest', type=Path); m.add_argument('--game-config', type=Path)
    b = sub.add_parser('backup'); b.add_argument('source', type=Path); b.add_argument('backup_parent', type=Path)
    g = sub.add_parser('migrate'); g.add_argument('source', type=Path); g.add_argument('destination', type=Path); g.add_argument('backup_parent', type=Path); g.add_argument('--relative', default='saves/dos.sav')
    for command in (b, g):
        command.add_argument('--confirm-game-closed', action='store_true', required=True)
    e = sub.add_parser('check-evidence'); e.add_argument('evidence', type=Path); e.add_argument('version'); e.add_argument('commit'); e.add_argument('sha256')
    a = p.parse_args(argv)
    try:
        if a.cmd == 'check-manifest':
            verify_manifest(json.loads(a.manifest.read_text(encoding='utf-8')))
            if a.game_config:
                verify_game_config(tomllib.loads(a.game_config.read_text(encoding='utf-8')))
            print('PASS: save path contract')
        elif a.cmd == 'backup':
            print(backup_tree(a.source, a.backup_parent))
        elif a.cmd == 'migrate':
            print(json.dumps(migrate_save(a.source, a.destination, a.backup_parent, a.relative)))
        else:
            verify_release_evidence(json.loads(a.evidence.read_text(encoding='utf-8')), a.version, a.commit, a.sha256); print('PASS: receipt structure (human claims not independently verified)')
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        p.exit(1, f'BLOCKED: {exc}\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
