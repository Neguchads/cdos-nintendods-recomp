"""Offline Nintendo DS EEPROM save interoperability (.sav / DeSmuME .dsv).

Supports inspecting, importing, and exporting exact 8,192-byte Castlevania:
Dawn of Sorrow EEPROM saves alongside DeSmuME .dsv files (8,192 + 122-byte footer
ending with ``|-DESMUME SAVE-|``) with automatic backup creation before overwrite.
"""

from __future__ import annotations

import argparse
import os
import struct
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

EEPROM_SIZE = 8192
DSV_FOOTER_SIZE = 122
DSV_BANNER = (
    b"|<--Snip above here to create a raw sav by excluding this DeSmuME savedata footer:"
)
DSV_COOKIE = b"|-DESMUME SAVE-|"


class SaveInteropError(ValueError):
    """Raised when a save file fails size, signature, or I/O validation."""


def parse_save_bytes(raw: bytes, expected_size: int = EEPROM_SIZE) -> tuple[bytes, str]:
    """Parse raw .sav or DeSmuME .dsv payload and return (eeprom_bytes, format)."""
    if expected_size <= 0:
        raise SaveInteropError(f"invalid expected_size: {expected_size}")
    if len(raw) == expected_size:
        return raw, "raw_sav"
    if len(raw) == expected_size + DSV_FOOTER_SIZE:
        if raw[-16:] != DSV_COOKIE:
            raise SaveInteropError("invalid DeSmuME .dsv footer signature")
        return raw[:expected_size], "desmume_dsv"
    raise SaveInteropError(
        f"expected {expected_size} (.sav) or {expected_size + DSV_FOOTER_SIZE} (.dsv) "
        f"bytes, got {len(raw)}"
    )


def format_dsv_bytes(eeprom: bytes, expected_size: int = EEPROM_SIZE) -> bytes:
    """Wrap raw EEPROM bytes into an exact DeSmuME .dsv payload."""
    if len(eeprom) != expected_size:
        raise SaveInteropError(
            f"expected {expected_size} bytes for .dsv export, got {len(eeprom)}"
        )
    save_type = 2 if expected_size == 8192 else 0
    addr_size = 2 if expected_size == 8192 else 0
    meta = struct.pack(
        "<6I",
        expected_size,
        expected_size,
        save_type,
        addr_size,
        expected_size,
        0,
    )
    payload = eeprom + DSV_BANNER + meta + DSV_COOKIE
    if len(payload) != expected_size + DSV_FOOTER_SIZE:
        raise AssertionError("internal .dsv footer size mismatch")
    return payload


def _write_atomic(path: Path, data: bytes) -> None:
    if path.is_dir():
        raise SaveInteropError(f"destination is a directory: {path}")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = path.with_name(path.name + ".tmp")
        with tmp_path.open("wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
    except OSError as exc:
        raise SaveInteropError(f"cannot write save file {path}: {exc}") from exc


def inspect_save(path: Path | str, expected_size: int = EEPROM_SIZE) -> dict[str, Any]:
    """Inspect a .sav or .dsv file and report detected format and validity."""
    p = Path(path)
    if not p.is_file():
        raise SaveInteropError(f"save file not found: {p}")
    try:
        raw = p.read_bytes()
    except OSError as exc:
        raise SaveInteropError(f"cannot read save file {p}: {exc}") from exc
    eeprom, fmt = parse_save_bytes(raw, expected_size=expected_size)
    return {
        "path": str(p),
        "format": fmt,
        "file_size": len(raw),
        "eeprom_size": len(eeprom),
        "non_ff_bytes": sum(1 for b in eeprom if b != 0xFF),
    }


def import_save(
    src: Path | str,
    dst: Path | str,
    backup_dir: Path | str | None = None,
    expected_size: int = EEPROM_SIZE,
) -> dict[str, Any]:
    """Validate src (.sav/.dsv), back up existing dst if present, and write dst."""
    src_path = Path(src)
    dst_path = Path(dst)
    if not src_path.is_file():
        raise SaveInteropError(f"source save not found: {src_path}")
    if dst_path.is_dir():
        raise SaveInteropError(f"destination is a directory: {dst_path}")
    try:
        src_bytes = src_path.read_bytes()
    except OSError as exc:
        raise SaveInteropError(f"cannot read source save {src_path}: {exc}") from exc
    eeprom, fmt = parse_save_bytes(src_bytes, expected_size=expected_size)

    backup_path: Path | None = None
    if dst_path.exists():
        bdir = Path(backup_dir) if backup_dir is not None else (dst_path.parent / "backups")
        try:
            bdir.mkdir(parents=True, exist_ok=True)
            existing_bytes = dst_path.read_bytes()
        except OSError as exc:
            raise SaveInteropError(f"cannot prepare backup for {dst_path}: {exc}") from exc
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        backup_path = bdir / f"{dst_path.stem}-pre-import-{stamp}{dst_path.suffix or '.sav'}"
        _write_atomic(backup_path, existing_bytes)

    _write_atomic(dst_path, eeprom)
    return {
        "source": str(src_path),
        "destination": str(dst_path),
        "format": fmt,
        "eeprom_size": len(eeprom),
        "backup_path": str(backup_path) if backup_path is not None else None,
    }


def export_save(
    src: Path | str,
    dst: Path | str,
    fmt: str = "auto",
    expected_size: int = EEPROM_SIZE,
) -> dict[str, Any]:
    """Export a validated raw .sav or .dsv save to .sav or DeSmuME .dsv."""
    src_path = Path(src)
    dst_path = Path(dst)
    if not src_path.is_file():
        raise SaveInteropError(f"source save not found: {src_path}")
    if dst_path.is_dir():
        raise SaveInteropError(f"destination is a directory: {dst_path}")
    try:
        src_bytes = src_path.read_bytes()
    except OSError as exc:
        raise SaveInteropError(f"cannot read source save {src_path}: {exc}") from exc
    eeprom, src_fmt = parse_save_bytes(src_bytes, expected_size=expected_size)

    target_fmt = fmt.lower()
    if target_fmt == "auto":
        target_fmt = "dsv" if dst_path.suffix.lower() == ".dsv" else "sav"
    if target_fmt not in ("sav", "dsv"):
        raise SaveInteropError(f"unsupported export format: {fmt}")

    out_bytes = format_dsv_bytes(eeprom, expected_size=expected_size) if target_fmt == "dsv" else eeprom
    _write_atomic(dst_path, out_bytes)
    return {
        "source": str(src_path),
        "source_format": src_fmt,
        "destination": str(dst_path),
        "export_format": target_fmt,
        "written_bytes": len(out_bytes),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Inspect, import, and export Nintendo DS 8 KB EEPROM saves (.sav / .dsv)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_inspect = sub.add_parser("inspect", help="Validate a .sav or .dsv save file.")
    p_inspect.add_argument("path", type=Path)

    p_import = sub.add_parser("import", help="Import a .sav or .dsv save with backup.")
    p_import.add_argument("src", type=Path)
    p_import.add_argument("dst", type=Path)
    p_import.add_argument("--backup-dir", type=Path, default=None)

    p_export = sub.add_parser("export", help="Export a save as .sav or DeSmuME .dsv.")
    p_export.add_argument("src", type=Path)
    p_export.add_argument("dst", type=Path)
    p_export.add_argument("--format", choices=("auto", "sav", "dsv"), default="auto")

    args = parser.parse_args(argv)
    try:
        if args.command == "inspect":
            res = inspect_save(args.path)
            print(
                f"OK format={res['format']} file_size={res['file_size']} "
                f"eeprom_size={res['eeprom_size']} non_ff={res['non_ff_bytes']}"
            )
        elif args.command == "import":
            res = import_save(args.src, args.dst, backup_dir=args.backup_dir)
            print(
                f"IMPORTED format={res['format']} dst={res['destination']} "
                f"backup={res['backup_path']}"
            )
        else:
            res = export_save(args.src, args.dst, fmt=args.format)
            print(
                f"EXPORTED format={res['export_format']} dst={res['destination']} "
                f"bytes={res['written_bytes']}"
            )
        return 0
    except SaveInteropError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
