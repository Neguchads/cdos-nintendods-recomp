#!/usr/bin/env python3
"""Auditoria estrutural offline de ROMs NDS, tabelas FAT/FNT, overlays ARM9/ARM7 e composicao de mods (#67)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Sequence

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import build_ptbr_patch as bp  # noqa: E402
from tools import vcdiff_ips as vi  # noqa: E402

STRUCTURAL_VERDICTS = (
    "clean",
    "compatible_with_warnings",
    "conflicting",
    "structurally_incompatible",
)


def nds_header_crc16(data: bytes | bytearray | memoryview) -> int:
    """Calcula CRC-16/MODBUS do cabecalho NDS [0x000..0x15D]."""
    if len(data) < 0x15E:
        return 0
    crc = 0xFFFF
    for byte in data[:0x15E]:
        crc ^= byte
        for _ in range(8):
            crc = ((crc >> 1) ^ 0xA001) if (crc & 1) else (crc >> 1)
    return crc & 0xFFFF


@dataclass(frozen=True)
class NdsOverlayEntry:
    id: int
    ram_addr: int
    ram_size: int
    bss_size: int
    static_init_start: int
    static_init_end: int
    file_id: int
    reserved: int
    fat_start: int
    fat_end: int
    fat_valid: bool


@dataclass
class NdsRomStructure:
    valid_header: bool
    header_crc_ok: bool
    game_code: str
    rom_size: int
    arm9_offset: int
    arm9_size: int
    arm7_offset: int
    arm7_size: int
    fnt_offset: int
    fnt_size: int
    fat_offset: int
    fat_size: int
    arm9_ovt_offset: int
    arm9_ovt_size: int
    arm7_ovt_offset: int
    arm7_ovt_size: int
    fat_entry_count: int
    invalid_fat_entries: int
    fat_ranges: list[tuple[int, int]] = field(default_factory=list)
    arm9_overlays: list[NdsOverlayEntry] = field(default_factory=list)
    arm7_overlays: list[NdsOverlayEntry] = field(default_factory=list)
    error: str = ""


@dataclass
class PatchStructuralDelta:
    label: str
    patch_sha1: str
    patch_sha256: str
    header_changed: bool = False
    arm9_changed: bool = False
    arm7_changed: bool = False
    fnt_changed: bool = False
    fat_changed: bool = False
    rom_expanded: bool = False
    ovt_relocated_or_resized: bool = False
    added_arm9_overlays: list[int] = field(default_factory=list)
    removed_arm9_overlays: list[int] = field(default_factory=list)
    modified_arm9_overlays: list[int] = field(default_factory=list)
    relocated_arm9_overlays: list[int] = field(default_factory=list)
    touched_fat_files: list[int] = field(default_factory=list)
    changed_bytes: int = 0


@dataclass
class ModCompositionAudit:
    schema: str
    verdict: str
    summary: str
    limitations: list[str]
    base_game_code: str
    base_rom_size: int
    base_sha1: str
    base_sha256: str
    composed_rom_size: int
    composed_sha1: str
    composed_sha256: str
    composed_header_valid: bool
    composed_structure_valid: bool
    raw_byte_overlaps: int
    arm9_code_overlaps: int
    fat_table_overlaps: int
    ovt_overlaps: int
    conflicting_overlay_ids: list[int]
    conflicting_fat_file_ids: list[int]
    findings: list[str]
    patch_deltas: list[PatchStructuralDelta]


def _in_bounds(off: int, sz: int, total: int) -> bool:
    if off < 0 or sz < 0:
        return False
    return (off <= total) if sz == 0 else (off + sz <= total)


def parse_nds_structure(rom: bytes) -> tuple[bool, NdsRomStructure]:
    """Analisa cabecalho, regioes ARM9/ARM7/FNT/FAT e tabelas de overlays ARM9/ARM7."""
    n = len(rom)
    if n < 0x200:
        return False, NdsRomStructure(
            valid_header=False,
            header_crc_ok=False,
            game_code="",
            rom_size=n,
            arm9_offset=0,
            arm9_size=0,
            arm7_offset=0,
            arm7_size=0,
            fnt_offset=0,
            fnt_size=0,
            fat_offset=0,
            fat_size=0,
            arm9_ovt_offset=0,
            arm9_ovt_size=0,
            arm7_ovt_offset=0,
            arm7_ovt_size=0,
            fat_entry_count=0,
            invalid_fat_entries=0,
            error="ROM menor que o cabecalho NDS de 512 bytes.",
        )

    game_code = "".join(chr(b) if 0x20 <= b < 0x7F else "?" for b in rom[0x0C:0x10])
    calc_crc = nds_header_crc16(rom)
    stored_crc = struct.unpack_from("<H", rom, 0x15E)[0]
    crc_ok = calc_crc == stored_crc

    (
        arm9_off,
        _,
        _,
        arm9_sz,
        arm7_off,
        _,
        _,
        arm7_sz,
        fnt_off,
        fnt_sz,
        fat_off,
        fat_sz,
        arm9_ovt_off,
        arm9_ovt_sz,
        arm7_ovt_off,
        arm7_ovt_sz,
    ) = struct.unpack_from("<16I", rom, 0x20)

    if not all(
        _in_bounds(o, s, n)
        for o, s in (
            (arm9_off, arm9_sz),
            (arm7_off, arm7_sz),
            (fnt_off, fnt_sz),
            (fat_off, fat_sz),
            (arm9_ovt_off, arm9_ovt_sz),
            (arm7_ovt_off, arm7_ovt_sz),
        )
    ):
        return False, NdsRomStructure(
            valid_header=False,
            header_crc_ok=crc_ok,
            game_code=game_code,
            rom_size=n,
            arm9_offset=arm9_off,
            arm9_size=arm9_sz,
            arm7_offset=arm7_off,
            arm7_size=arm7_sz,
            fnt_offset=fnt_off,
            fnt_size=fnt_sz,
            fat_offset=fat_off,
            fat_size=fat_sz,
            arm9_ovt_offset=arm9_ovt_off,
            arm9_ovt_size=arm9_ovt_sz,
            arm7_ovt_offset=arm7_ovt_off,
            arm7_ovt_size=arm7_ovt_sz,
            fat_entry_count=0,
            invalid_fat_entries=0,
            error="Cabecalho NDS aponta secao fora dos limites da ROM.",
        )

    if fat_sz % 8 != 0 or arm9_ovt_sz % 32 != 0 or arm7_ovt_sz % 32 != 0:
        return False, NdsRomStructure(
            valid_header=False,
            header_crc_ok=crc_ok,
            game_code=game_code,
            rom_size=n,
            arm9_offset=arm9_off,
            arm9_size=arm9_sz,
            arm7_offset=arm7_off,
            arm7_size=arm7_sz,
            fnt_offset=fnt_off,
            fnt_size=fnt_sz,
            fat_offset=fat_off,
            fat_size=fat_sz,
            arm9_ovt_offset=arm9_ovt_off,
            arm9_ovt_size=arm9_ovt_sz,
            arm7_ovt_offset=arm7_ovt_off,
            arm7_ovt_size=arm7_ovt_sz,
            fat_entry_count=0,
            invalid_fat_entries=0,
            error="Tamanho de FAT ou tabela de overlays nao e multiplo da entrada.",
        )

    fat_count = fat_sz // 8
    fat_ranges: list[tuple[int, int]] = []
    invalid_fat = 0
    for fi in range(fat_count):
        st, en = struct.unpack_from("<II", rom, fat_off + fi * 8)
        fat_ranges.append((st, en))
        if st == 0xFFFFFFFF and en == 0xFFFFFFFF:
            continue
        if en < st or en > n:
            invalid_fat += 1

    def parse_ovt(ovt_off: int, ovt_sz: int) -> list[NdsOverlayEntry]:
        out: list[NdsOverlayEntry] = []
        for idx in range(ovt_sz // 32):
            ov_id, ram_addr, ram_sz, bss_sz, s_st, s_en, file_id, res = struct.unpack_from(
                "<8I", rom, ovt_off + idx * 32
            )
            fst, fen, ok_fat = 0, 0, False
            if file_id < fat_count:
                fst, fen = fat_ranges[file_id]
                ok_fat = fen > fst and fen <= n
            out.append(
                NdsOverlayEntry(
                    id=ov_id,
                    ram_addr=ram_addr,
                    ram_size=ram_sz,
                    bss_size=bss_sz,
                    static_init_start=s_st,
                    static_init_end=s_en,
                    file_id=file_id,
                    reserved=res,
                    fat_start=fst,
                    fat_end=fen,
                    fat_valid=ok_fat,
                )
            )
        return out

    arm9_ovs = parse_ovt(arm9_ovt_off, arm9_ovt_sz)
    arm7_ovs = parse_ovt(arm7_ovt_off, arm7_ovt_sz)

    err = ""
    ok = True
    if not crc_ok:
        ok = False
        err = f"CRC-16 do cabecalho NDS invalido (calculado=0x{calc_crc:04x}, salvo=0x{stored_crc:04x})."
    elif any(not ov.fat_valid for ov in arm9_ovs):
        ok = False
        err = "Overlay ARM9 aponta para entrada FAT ausente ou fora dos limites da ROM."
    elif any(not ov.fat_valid for ov in arm7_ovs):
        ok = False
        err = "Overlay ARM7 aponta para entrada FAT ausente ou fora dos limites da ROM."

    return ok, NdsRomStructure(
        valid_header=True,
        header_crc_ok=crc_ok,
        game_code=game_code,
        rom_size=n,
        arm9_offset=arm9_off,
        arm9_size=arm9_sz,
        arm7_offset=arm7_off,
        arm7_size=arm7_sz,
        fnt_offset=fnt_off,
        fnt_size=fnt_sz,
        fat_offset=fat_off,
        fat_size=fat_sz,
        arm9_ovt_offset=arm9_ovt_off,
        arm9_ovt_size=arm9_ovt_sz,
        arm7_ovt_offset=arm7_ovt_off,
        arm7_ovt_size=arm7_ovt_sz,
        fat_entry_count=fat_count,
        invalid_fat_entries=invalid_fat,
        fat_ranges=fat_ranges,
        arm9_overlays=arm9_ovs,
        arm7_overlays=arm7_ovs,
        error=err,
    )


def _find_xdelta3_exe() -> Path | None:
    local_bin = ROOT / "runtime" / ("xdelta3.exe" if os.name == "nt" else "xdelta3")
    if local_bin.is_file():
        return local_bin
    on_path = shutil.which("xdelta3")
    return Path(on_path) if on_path else None


def apply_input_to_rom(base_rom: bytes, patch_or_rom_path: Path) -> tuple[bytes, str, str]:
    """Aplica patch (.ips / .dospatch / .xdelta) ou le ROM ja patcheada (.nds), retornando (bytes, sha1, sha256)."""
    raw = patch_or_rom_path.read_bytes()
    sha1 = hashlib.sha1(raw).hexdigest()
    sha256 = hashlib.sha256(raw).hexdigest()

    if patch_or_rom_path.suffix.lower() == ".nds" and len(raw) >= 0x200:
        return raw, sha1, sha256

    fmt = vi.detect_patch_format(raw)
    if fmt == "dospatch":
        return bp.decode_and_apply_dospatch(base_rom, raw), sha1, sha256
    if fmt == "ips":
        return vi.apply_ips(base_rom, raw), sha1, sha256
    if fmt == "vcdiff":
        try:
            return vi.apply_vcdiff(base_rom, raw), sha1, sha256
        except NotImplementedError:
            xd = _find_xdelta3_exe()
            if xd is None:
                raise RuntimeError(
                    f"Patch VCDIFF usa compressao secundaria e xdelta3 nao esta disponivel: {patch_or_rom_path.name}"
                )
            with tempfile.TemporaryDirectory() as tmp:
                tp = Path(tmp)
                src_p = tp / "base.nds"
                dst_p = tp / "out.nds"
                src_p.write_bytes(base_rom)
                subprocess.run(
                    [str(xd), "-d", "-f", "-s", str(src_p), str(patch_or_rom_path), str(dst_p)],
                    check=True,
                )
                return dst_p.read_bytes(), sha1, sha256
    raise ValueError(f"Formato nao suportado para '{patch_or_rom_path.name}': '{fmt}'.")


def _region_differs(a: bytes, b: bytes, off: int, sz: int) -> bool:
    if sz <= 0:
        return False
    end = off + sz
    if off < len(a) and off < len(b) and end <= len(a) and end <= len(b):
        return memoryview(a)[off:end] != memoryview(b)[off:end]
    lim = min(end, max(len(a), len(b)))
    for i in range(off, lim):
        ba = a[i] if i < len(a) else 0xFF
        bb = b[i] if i < len(b) else 0xFF
        if ba != bb:
            return True
    return False


def diff_patched_structure(
    base_rom: bytes,
    base_st: NdsRomStructure,
    patched_rom: bytes,
    patched_st: NdsRomStructure,
    *,
    label: str,
    patch_sha1: str = "",
    patch_sha256: str = "",
) -> PatchStructuralDelta:
    """Compara delta estrutural (regioes, FAT e tabela de overlays) entre ROM base e ROM patcheada."""
    min_len = min(len(base_rom), len(patched_rom))
    max_len = max(len(base_rom), len(patched_rom))
    changed = max_len - min_len
    for i in range(min_len):
        if base_rom[i] != patched_rom[i]:
            changed += 1

    header_changed = _region_differs(base_rom, patched_rom, 0, 0x15E) or _region_differs(
        base_rom, patched_rom, 0x160, 0xA0
    )

    base_ov_map = {ov.id: ov for ov in base_st.arm9_overlays}
    pat_ov_map = {ov.id: ov for ov in patched_st.arm9_overlays}

    added_ovs: list[int] = []
    removed_ovs: list[int] = []
    relocated_ovs: list[int] = []
    modified_ovs: list[int] = []

    for ov_id, ov in pat_ov_map.items():
        b_ov = base_ov_map.get(ov_id)
        if b_ov is None:
            added_ovs.append(ov_id)
            continue
        if (
            ov.ram_addr != b_ov.ram_addr
            or ov.ram_size != b_ov.ram_size
            or ov.file_id != b_ov.file_id
            or ov.fat_start != b_ov.fat_start
            or ov.fat_end != b_ov.fat_end
        ):
            relocated_ovs.append(ov_id)
        if b_ov.fat_valid and _region_differs(
            base_rom, patched_rom, b_ov.fat_start, b_ov.fat_end - b_ov.fat_start
        ):
            modified_ovs.append(ov_id)

    for ov_id in base_ov_map:
        if ov_id not in pat_ov_map:
            removed_ovs.append(ov_id)

    touched_fat: list[int] = []
    for fi in range(base_st.fat_entry_count):
        foff = base_st.fat_offset + fi * 8
        fat_entry_diff = _region_differs(base_rom, patched_rom, foff, 8)
        st, en = base_st.fat_ranges[fi]
        data_diff = en > st and _region_differs(base_rom, patched_rom, st, en - st)
        if fat_entry_diff or data_diff:
            touched_fat.append(fi)

    ovt_changed = (
        patched_st.arm9_ovt_offset != base_st.arm9_ovt_offset
        or patched_st.arm9_ovt_size != base_st.arm9_ovt_size
        or patched_st.arm7_ovt_offset != base_st.arm7_ovt_offset
        or patched_st.arm7_ovt_size != base_st.arm7_ovt_size
    )

    return PatchStructuralDelta(
        label=label,
        patch_sha1=patch_sha1,
        patch_sha256=patch_sha256,
        header_changed=header_changed,
        arm9_changed=_region_differs(base_rom, patched_rom, base_st.arm9_offset, base_st.arm9_size),
        arm7_changed=_region_differs(base_rom, patched_rom, base_st.arm7_offset, base_st.arm7_size),
        fnt_changed=_region_differs(base_rom, patched_rom, base_st.fnt_offset, base_st.fnt_size),
        fat_changed=_region_differs(base_rom, patched_rom, base_st.fat_offset, base_st.fat_size),
        rom_expanded=len(patched_rom) > len(base_rom),
        ovt_relocated_or_resized=ovt_changed,
        added_arm9_overlays=sorted(added_ovs),
        removed_arm9_overlays=sorted(removed_ovs),
        modified_arm9_overlays=sorted(modified_ovs),
        relocated_arm9_overlays=sorted(relocated_ovs),
        touched_fat_files=touched_fat,
        changed_bytes=changed,
    )


def _in_span(idx: int, off: int, sz: int) -> bool:
    return sz > 0 and off <= idx < (off + sz)


def audit_rom_and_patches(
    base_rom: bytes,
    patch_views: Sequence[tuple[str, bytes, str, str]],
) -> ModCompositionAudit:
    """Executa composicao 3-way em memoria (se houver patches) e classifica conflitos estruturais."""
    base_sha1 = hashlib.sha1(base_rom).hexdigest()
    base_sha256 = hashlib.sha256(base_rom).hexdigest()
    base_ok, base_st = parse_nds_structure(base_rom)

    limitations = [
        "Auditoria estrutural analisa cabecalho NDS, CRC-16, FNT, FAT e tabelas de overlays ARM9/ARM7; passar na auditoria NAO comprova compatibilidade completa de gameplay.",
        "Nenhuma ASM de terceiros e reescrita ou realocada automaticamente.",
    ]

    if not base_ok:
        return ModCompositionAudit(
            schema="cdos.mod-structural-audit.v1",
            verdict="structurally_incompatible",
            summary=f"ROM base falhou na validacao estrutural NDS: {base_st.error}",
            limitations=limitations,
            base_game_code=base_st.game_code,
            base_rom_size=len(base_rom),
            base_sha1=base_sha1,
            base_sha256=base_sha256,
            composed_rom_size=len(base_rom),
            composed_sha1=base_sha1,
            composed_sha256=base_sha256,
            composed_header_valid=base_st.header_crc_ok,
            composed_structure_valid=False,
            raw_byte_overlaps=0,
            arm9_code_overlaps=0,
            fat_table_overlaps=0,
            ovt_overlaps=0,
            conflicting_overlay_ids=[],
            conflicting_fat_file_ids=[],
            findings=[base_st.error],
            patch_deltas=[],
        )

    composed = bytearray(base_rom)
    touched = bytearray(len(base_rom))
    collided = bytearray(len(base_rom))
    raw_overlaps = 0
    arm9_overlaps = 0
    fat_overlaps = 0
    ovt_overlaps = 0
    deltas: list[PatchStructuralDelta] = []

    for label, patched, p_sha1, p_sha256 in patch_views:
        _, p_st = parse_nds_structure(patched)
        deltas.append(
            diff_patched_structure(
                base_rom,
                base_st,
                patched,
                p_st,
                label=label,
                patch_sha1=p_sha1,
                patch_sha256=p_sha256,
            )
        )
        if len(patched) > len(composed):
            ext = len(patched) - len(composed)
            composed.extend(b"\xff" * ext)
            touched.extend(b"\x00" * ext)
            collided.extend(b"\x00" * ext)

        for k in range(len(patched)):
            base_b = base_rom[k] if k < len(base_rom) else 0xFF
            pb = patched[k]
            if pb != base_b:
                if k not in (0x15E, 0x15F) and touched[k] and composed[k] != pb:
                    raw_overlaps += 1
                    if not collided[k]:
                        collided[k] = 1
                        if _in_span(k, base_st.arm9_offset, base_st.arm9_size):
                            arm9_overlaps += 1
                        if _in_span(k, base_st.fat_offset, base_st.fat_size):
                            fat_overlaps += 1
                        if _in_span(k, base_st.arm9_ovt_offset, base_st.arm9_ovt_size) or _in_span(
                            k, base_st.arm7_ovt_offset, base_st.arm7_ovt_size
                        ):
                            ovt_overlaps += 1
                composed[k] = pb
                touched[k] = 1

    if patch_views and len(composed) >= 0x160:
        struct.pack_into("<H", composed, 0x15E, nds_header_crc16(composed))

    comp_bytes = bytes(composed)
    comp_ok, comp_st = parse_nds_structure(comp_bytes)

    seen_ov: set[int] = set()
    conflict_ov: set[int] = set()
    seen_fat: set[int] = set()
    conflict_fat: set[int] = set()
    ovt_restruct_count = 0
    any_ov_reloc = False
    any_code = False
    any_expand = False

    for d in deltas:
        if d.ovt_relocated_or_resized or d.added_arm9_overlays or d.removed_arm9_overlays:
            ovt_restruct_count += 1
            any_ov_reloc = True
        if d.relocated_arm9_overlays:
            any_ov_reloc = True
        if d.arm9_changed or d.arm7_changed:
            any_code = True
        if d.rom_expanded:
            any_expand = True

        patch_ovs = (
            set(d.added_arm9_overlays)
            | set(d.removed_arm9_overlays)
            | set(d.relocated_arm9_overlays)
            | set(d.modified_arm9_overlays)
        )
        for ov_id in patch_ovs:
            if ov_id in seen_ov:
                conflict_ov.add(ov_id)
            else:
                seen_ov.add(ov_id)

        for fi in d.touched_fat_files:
            if fi in seen_fat:
                conflict_fat.add(fi)
            else:
                seen_fat.add(fi)

    findings: list[str] = []
    verdict = "clean"

    if not comp_ok:
        verdict = "structurally_incompatible"
        findings.append(f"ROM final falhou na validacao estrutural NDS: {comp_st.error}")
    if ovt_restruct_count >= 2 or (ovt_restruct_count >= 1 and (ovt_overlaps > 0 or fat_overlaps > 0)):
        verdict = "structurally_incompatible"
        findings.append(
            "Multiplas reestruturacoes de tabela de overlays ou colisao em FAT/OVT (requer adaptacao manual)."
        )
    if arm9_overlaps > 0 or fat_overlaps > 0 or ovt_overlaps > 0:
        verdict = "structurally_incompatible"
        findings.append(
            f"Sobreposicao critica em estrutura: ARM9={arm9_overlaps}B, FAT={fat_overlaps}B, OVT={ovt_overlaps}B."
        )
    if conflict_ov:
        verdict = "structurally_incompatible"
        ids_str = ", ".join(str(x) for x in sorted(conflict_ov))
        findings.append(f"Conflito compartilhado no(s) overlay(s) ARM9: {ids_str}.")

    if verdict != "structurally_incompatible" and (raw_overlaps > 0 or conflict_fat):
        verdict = "conflicting"
        findings.append(
            f"Sobreposicao de dados entre patches: {raw_overlaps} byte(s), {len(conflict_fat)} arquivo(s) FAT compartilhado(s)."
        )

    if verdict == "clean" and (any_ov_reloc or any_code or any_expand):
        verdict = "compatible_with_warnings"
        findings.append(
            "Zero sobreposicoes de bytes, mas ha mudanca de codigo ARM9/ARM7 ou tabela de overlays (validacao de gameplay pendente)."
        )

    if not findings:
        findings.append("Cabecalho, FAT/FNT e overlays integros sem sobreposicao.")

    if verdict == "clean":
        summary = "Auditoria estrutural limpa (ROM/patches disjuntos com cabecalho, FAT e overlays integros)."
    elif verdict == "compatible_with_warnings":
        summary = "Auditoria estrutural aprovada com avisos (alteracao de codigo/overlays; requer playtest)."
    elif verdict == "conflicting":
        summary = f"Conflito de dados entre patches detectado ({raw_overlaps} byte(s) sobreposto(s))."
    else:
        summary = findings[0]

    return ModCompositionAudit(
        schema="cdos.mod-structural-audit.v1",
        verdict=verdict,
        summary=summary,
        limitations=limitations,
        base_game_code=base_st.game_code,
        base_rom_size=len(base_rom),
        base_sha1=base_sha1,
        base_sha256=base_sha256,
        composed_rom_size=len(comp_bytes),
        composed_sha1=hashlib.sha1(comp_bytes).hexdigest(),
        composed_sha256=hashlib.sha256(comp_bytes).hexdigest(),
        composed_header_valid=comp_st.valid_header and comp_st.header_crc_ok,
        composed_structure_valid=comp_ok,
        raw_byte_overlaps=raw_overlaps,
        arm9_code_overlaps=arm9_overlaps,
        fat_table_overlaps=fat_overlaps,
        ovt_overlaps=ovt_overlaps,
        conflicting_overlay_ids=sorted(conflict_ov),
        conflicting_fat_file_ids=sorted(conflict_fat),
        findings=findings,
        patch_deltas=deltas,
    )


def render_markdown_report(audit: ModCompositionAudit) -> str:
    """Renderiza relatorio Markdown reproduzivel sem dados binarios protegidos."""
    lines = [
        "# Relatorio de Auditoria Estrutural de ROM / Mods",
        "",
        f"- **Veredicto:** `{audit.verdict}`",
        f"- **Resumo:** {audit.summary}",
        f"- **ROM base:** `{audit.base_game_code}` ({audit.base_rom_size} bytes, SHA-1 `{audit.base_sha1}`)",
        f"- **ROM composta:** {audit.composed_rom_size} bytes, SHA-1 `{audit.composed_sha1}`, CRC/estrutura ok = `{audit.composed_structure_valid}`",
        f"- **Sobreposicoes:** raw={audit.raw_byte_overlaps} B, arm9={audit.arm9_code_overlaps} B, fat={audit.fat_table_overlaps} B, ovt={audit.ovt_overlaps} B",
        "",
        "## Achados",
    ]
    for f in audit.findings:
        lines.append(f"- {f}")
    if audit.patch_deltas:
        lines.extend(["", "## Patches em Ordem"])
        for d in audit.patch_deltas:
            lines.append(
                f"- `{d.label}` (SHA-1 `{d.patch_sha1[:12]}`): {d.changed_bytes} B alterados, "
                f"arm9={d.arm9_changed}, ovt_reloc={d.ovt_relocated_or_resized}, "
                f"added_ov={d.added_arm9_overlays}, mod_ov={d.modified_arm9_overlays}"
            )
    lines.extend(["", "## Limitacoes"])
    for lim in audit.limitations:
        lines.append(f"- {lim}")
    lines.append("")
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Audita estrutura NDS (header/FAT/FNT/overlays) e detecta conflitos estruturais entre patches."
    )
    parser.add_argument("--base", type=Path, required=True, help="Caminho da ROM USA ACVE base (.nds)")
    parser.add_argument(
        "--patch",
        type=Path,
        action="append",
        default=[],
        help="Patch (.ips, .xdelta, .dospatch) ou ROM patcheada (.nds) em ordem de composicao",
    )
    parser.add_argument("--json-out", type=Path, default=None, help="Escreve relatorio JSON reproduzivel")
    parser.add_argument("--md-out", type=Path, default=None, help="Escreve relatorio Markdown")
    args = parser.parse_args(argv)

    base_rom = args.base.read_bytes()
    views: list[tuple[str, bytes, str, str]] = []
    for p in args.patch:
        patched, p_sha1, p_sha256 = apply_input_to_rom(base_rom, p)
        views.append((p.name, patched, p_sha1, p_sha256))

    audit = audit_rom_and_patches(base_rom, views)
    print(f"[mod-audit] verdict={audit.verdict} game={audit.base_game_code} size={audit.composed_rom_size}")
    print(f"[mod-audit] {audit.summary}")
    for finding in audit.findings:
        print(f"  - {finding}")

    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(
            json.dumps(asdict(audit), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    if args.md_out is not None:
        args.md_out.parent.mkdir(parents=True, exist_ok=True)
        args.md_out.write_text(render_markdown_report(audit), encoding="utf-8")

    return 2 if audit.verdict == "structurally_incompatible" else 0


if __name__ == "__main__":
    raise SystemExit(main())
