#!/usr/bin/env python3
"""Testes clean-room da auditoria estrutural de ROM/overlays/FAT (#67)."""

from __future__ import annotations

import json
import struct
import tempfile
import unittest
from pathlib import Path

from tools import build_ptbr_patch as bp
from tools import mod_audit as ma


def make_synthetic_nds_rom() -> bytes:
    """Cria ROM NDS sintetica 100% clean-room (4 arquivos FAT, 2 overlays ARM9)."""
    rom = bytearray(0x2000)
    rom[0x0C:0x10] = b"TEST"
    # ARM9 [0x200..0x600], ARM7 [0x600..0x700], FNT [0x700..0x740]
    struct.pack_into("<II", rom, 0x20, 0x0200, 0x0000)
    struct.pack_into("<II", rom, 0x28, 0x0200, 0x0400)
    struct.pack_into("<II", rom, 0x30, 0x0600, 0x0000)
    struct.pack_into("<II", rom, 0x38, 0x0600, 0x0100)
    struct.pack_into("<II", rom, 0x40, 0x0700, 0x0040)
    # FAT [0x800..0x820] -> 4 entradas
    struct.pack_into("<II", rom, 0x48, 0x0800, 0x0020)
    # ARM9 OVT [0x900..0x940] -> 2 overlays (IDs 0 e 1 -> file_id 0 e 1)
    struct.pack_into("<II", rom, 0x50, 0x0900, 0x0040)

    for fi in range(4):
        struct.pack_into("<II", rom, 0x0800 + fi * 8, 0x1000 + fi * 0x0200, 0x1200 + fi * 0x0200)
    for ov in range(2):
        struct.pack_into(
            "<8I",
            rom,
            0x0900 + ov * 32,
            ov,
            0x02100000 + ov * 0x1000,
            0x0200,
            0,
            0,
            0,
            ov,
            0,
        )
    struct.pack_into("<H", rom, 0x15E, ma.nds_header_crc16(rom))
    return bytes(rom)


def make_ips(writes: list[tuple[int, bytes]]) -> bytes:
    buf = bytearray(b"PATCH")
    for off, data in writes:
        buf.extend(off.to_bytes(3, "big"))
        buf.extend(len(data).to_bytes(2, "big"))
        buf.extend(data)
    buf.extend(b"EOF")
    return bytes(buf)


class TestModAudit(unittest.TestCase):
    def test_baseline_structure_parses_cleanly(self) -> None:
        base = make_synthetic_nds_rom()
        ok, st = ma.parse_nds_structure(base)
        self.assertTrue(ok, st.error)
        self.assertEqual(st.game_code, "TEST")
        self.assertEqual(st.fat_entry_count, 4)
        self.assertEqual(len(st.arm9_overlays), 2)
        self.assertTrue(all(ov.fat_valid for ov in st.arm9_overlays))

    def test_disjoint_fat_addons_are_clean(self) -> None:
        base = make_synthetic_nds_rom()
        p_a = bytearray(base)
        p_b = bytearray(base)
        p_a[0x1410] = 0xAA  # FAT file 2
        p_b[0x1610] = 0xBB  # FAT file 3
        audit = ma.audit_rom_and_patches(
            base,
            [("a.ips", bytes(p_a), "1" * 40, "2" * 64), ("b.ips", bytes(p_b), "3" * 40, "4" * 64)],
        )
        self.assertEqual(audit.verdict, "clean")
        self.assertEqual(audit.raw_byte_overlaps, 0)
        self.assertTrue(audit.composed_structure_valid)

    def test_overlapping_fat_data_is_conflicting(self) -> None:
        base = make_synthetic_nds_rom()
        p_a = bytearray(base)
        p_c = bytearray(base)
        p_a[0x1420] = 0x11
        p_c[0x1420] = 0x22
        audit = ma.audit_rom_and_patches(
            base,
            [("a.ips", bytes(p_a), "1" * 40, "2" * 64), ("c.ips", bytes(p_c), "5" * 40, "6" * 64)],
        )
        self.assertEqual(audit.verdict, "conflicting")
        self.assertEqual(audit.raw_byte_overlaps, 1)
        self.assertIn(2, audit.conflicting_fat_file_ids)

    def test_shared_overlay_modification_is_structurally_incompatible(self) -> None:
        base = make_synthetic_nds_rom()
        ov_a = bytearray(base)
        ov_b = bytearray(base)
        ov_a[0x1010] = 0x11  # Overlay 0 (FAT file 0)
        ov_b[0x1020] = 0x22
        audit = ma.audit_rom_and_patches(
            base,
            [("ovA", bytes(ov_a), "1" * 40, "2" * 64), ("ovB", bytes(ov_b), "3" * 40, "4" * 64)],
        )
        self.assertEqual(audit.verdict, "structurally_incompatible")
        self.assertIn(0, audit.conflicting_overlay_ids)

    def test_dsvedit_single_added_overlay_produces_warnings(self) -> None:
        base = make_synthetic_nds_rom()
        ptbr = bytearray(base)
        ptbr.extend(b"\x00" * 0x1000)
        struct.pack_into("<II", ptbr, 0x48, 0x2000, 0x0028)  # 5 FAT entries
        struct.pack_into("<II", ptbr, 0x50, 0x2100, 0x0060)  # 3 overlays
        for fi in range(5):
            struct.pack_into("<II", ptbr, 0x2000 + fi * 8, 0x2400 + fi * 0x100, 0x2500 + fi * 0x100)
        for ov in range(3):
            struct.pack_into(
                "<8I",
                ptbr,
                0x2100 + ov * 32,
                ov,
                0x02100000 + ov * 0x1000,
                0x0100,
                0,
                0,
                0,
                ov,
                0,
            )
        struct.pack_into("<H", ptbr, 0x15E, ma.nds_header_crc16(ptbr))

        audit = ma.audit_rom_and_patches(
            base, [("ptbr-dsvedit", bytes(ptbr), "a" * 40, "b" * 64)]
        )
        self.assertEqual(audit.verdict, "compatible_with_warnings")
        self.assertEqual(audit.patch_deltas[0].added_arm9_overlays, [2])
        self.assertTrue(audit.composed_structure_valid)

    def test_cli_json_and_dospatch_execution(self) -> None:
        base = make_synthetic_nds_rom()
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            base_p = tp / "base.nds"
            ips_p = tp / "data_b.ips"
            dp_p = tp / "arm9_a.dospatch"
            json_p = tp / "report.json"
            md_p = tp / "report.md"

            base_p.write_bytes(base)
            ips_p.write_bytes(make_ips([(0x1610, b"\xaa\xbb")]))
            arm9_target = bytearray(base)
            arm9_target[0x0220] = 0x55
            dp_p.write_bytes(bp.encode_dospatch(base, bytes(arm9_target)))

            rc = ma.main(
                [
                    "--base",
                    str(base_p),
                    "--patch",
                    str(ips_p),
                    "--patch",
                    str(dp_p),
                    "--json-out",
                    str(json_p),
                    "--md-out",
                    str(md_p),
                ]
            )
            self.assertEqual(rc, 0)
            rep = json.loads(json_p.read_text(encoding="utf-8"))
            self.assertEqual(rep["verdict"], "compatible_with_warnings")
            self.assertEqual(rep["raw_byte_overlaps"], 0)
            self.assertTrue(md_p.is_file())


if __name__ == "__main__":
    unittest.main()
