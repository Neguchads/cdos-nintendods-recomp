"""Tests for tools/save_interop.py (.sav / DeSmuME .dsv interoperability)."""

from __future__ import annotations

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import save_interop  # noqa: E402


class SaveInteropTests(unittest.TestCase):
    def setUp(self) -> None:
        self.eeprom = bytes((i * 17 + 3) & 0xFF for i in range(save_interop.EEPROM_SIZE))

    def test_raw_sav_inspect_and_dsv_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            sav_path = tmp_path / "dos.sav"
            dsv_path = tmp_path / "dos.dsv"
            sav_path.write_bytes(self.eeprom)

            info = save_interop.inspect_save(sav_path)
            self.assertEqual(info["format"], "raw_sav")
            self.assertEqual(info["eeprom_size"], save_interop.EEPROM_SIZE)

            exp_res = save_interop.export_save(sav_path, dsv_path)
            self.assertEqual(exp_res["export_format"], "dsv")
            self.assertEqual(
                exp_res["written_bytes"],
                save_interop.EEPROM_SIZE + save_interop.DSV_FOOTER_SIZE,
            )

            dsv_info = save_interop.inspect_save(dsv_path)
            self.assertEqual(dsv_info["format"], "desmume_dsv")
            self.assertEqual(dsv_info["eeprom_size"], save_interop.EEPROM_SIZE)

            reimported = tmp_path / "reimported.sav"
            save_interop.import_save(dsv_path, reimported)
            self.assertEqual(reimported.read_bytes(), self.eeprom)

    def test_import_creates_backup_of_existing_save(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            existing_data = b"\xAA" * save_interop.EEPROM_SIZE
            dst = tmp_path / "saves" / "dos.sav"
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(existing_data)

            src_dsv = tmp_path / "incoming.dsv"
            src_dsv.write_bytes(save_interop.format_dsv_bytes(self.eeprom))

            res = save_interop.import_save(src_dsv, dst)
            self.assertEqual(dst.read_bytes(), self.eeprom)
            self.assertIsNotNone(res["backup_path"])
            backup = Path(res["backup_path"])
            self.assertTrue(backup.is_file())
            self.assertEqual(backup.read_bytes(), existing_data)

    def test_rejects_bad_dsv_cookie_and_wrong_sizes(self) -> None:
        bad_dsv = bytearray(save_interop.format_dsv_bytes(self.eeprom))
        bad_dsv[-2] ^= 0x55
        with self.assertRaises(save_interop.SaveInteropError):
            save_interop.parse_save_bytes(bytes(bad_dsv))

        for bad_size in (0, 512, 8191, 8193, 8315, 65536):
            with self.assertRaises(save_interop.SaveInteropError):
                save_interop.parse_save_bytes(b"\xFF" * bad_size)

    def test_cli_subcommands(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            sav_path = tmp_path / "dos.sav"
            dsv_path = tmp_path / "out.dsv"
            sav_path.write_bytes(self.eeprom)

            out = io.StringIO()
            with redirect_stdout(out):
                rc = save_interop.main(["inspect", str(sav_path)])
            self.assertEqual(rc, 0)
            self.assertIn("format=raw_sav", out.getvalue())

            out = io.StringIO()
            with redirect_stdout(out):
                rc = save_interop.main(["export", str(sav_path), str(dsv_path)])
            self.assertEqual(rc, 0)
            self.assertIn("format=dsv", out.getvalue())

            bad_path = tmp_path / "truncated.sav"
            bad_path.write_bytes(b"\x00" * 64)
            err = io.StringIO()
            with redirect_stderr(err):
                rc = save_interop.main(["inspect", str(bad_path)])
            self.assertEqual(rc, 1)
            self.assertIn("ERROR:", err.getvalue())

    def test_directory_destination_raises_save_interop_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            sav_path = tmp_path / "dos.sav"
            sav_path.write_bytes(self.eeprom)
            dst_dir = tmp_path / "dir_target"
            dst_dir.mkdir()
            with self.assertRaises(save_interop.SaveInteropError):
                save_interop.import_save(sav_path, dst_dir)
            with self.assertRaises(save_interop.SaveInteropError):
                save_interop.export_save(sav_path, dst_dir)


if __name__ == "__main__":
    unittest.main()
