# Mod Compatibility & Structural Overlay Audit (`#67`)

**[English](#english) | [Português (BR)](#português-br)**

---

<a id="english"></a>

## English

### Overview

*Castlevania: Dawn of Sorrow: Recompiled* combines **declarative policy checks** (`ConflictEngine` in `dos_mod_registry.{h,cpp}` and `tools/mod_resolver.py`) with **structural Nintendo DS binary inspection** (`dos_nds_rom_audit.{h,cpp}` and [`tools/mod_audit.py`](../tools/mod_audit.py)) before booting or hot-swapping an in-memory ROM.

> [!IMPORTANT]
> **Import != Boot != Gameplay.** Passing structural verification guarantees a valid Nintendo DS header, CRC-16/MODBUS (`0x15E..0x15F`), in-bounds ARM9/ARM7/FNT/FAT sections, and non-colliding overlay table edits. It does **not** prove full-game script, event, or audio compatibility across late-game rooms.

---

### Audit Layers

1. **Registry & Policy (`ConflictEngine`):**
   - Enforces clean USA `ACVE` base SHA-1 match (`47530ff87e608f88105a314fdf36dc385f8dec94`) and `cdos-recomp-v1` runtime compatibility.
   - Separates mutually exclusive overhaul `"campaigns"` from modular stackable `"addons"` in [`mods/registry.json`](../mods/registry.json).
   - Preserves zero bundled third-party patches/ROMs and keeps `@OerstedLAL` mods permanently excluded (`#43`).
   - Isolates cartridge saves and savestates per `<profile_id>-v<version>-<modset_hash>`.
2. **NDS Structure & Overlay Diagnostics (`dos_nds_rom_audit.{h,cpp}` / `tools/mod_audit.py`):**
   - Parses header section ranges (`ARM9`, `ARM7`, `FNT`, `FAT`, `ARM9 OVT`, `ARM7 OVT`), verifies header CRC-16, validates all FAT bounds, and resolves every ARM9/ARM7 overlay `file_id` (`32`-byte entries) against FAT.
   - Computes per-patch deltas (`header_changed`, `arm9_changed`, `arm7_changed`, `fnt_changed`, `fat_changed`, `ovt_relocated_or_resized`, `added_arm9_overlays`, `removed_arm9_overlays`, `relocated_arm9_overlays`, `modified_arm9_overlays`, `touched_fat_files`).
   - Tracks region-level overlaps across modular add-on stacks (`raw_byte_overlaps`, `arm9_code_overlaps`, `fat_table_overlaps`, `ovt_overlaps`, `conflicting_overlay_ids`, `conflicting_fat_file_ids`).
   - Classifies every composition into:
     - `clean` — valid structure, zero byte overlaps, disjoint asset/FAT writes.
     - `compatible_with_warnings` — zero overlaps and valid structure, with ARM9/ARM7 code, ROM expansion, or single OVT structural changes (gameplay playtest still required).
     - `conflicting` — overlapping asset/data bytes or shared FAT files (`!=` critical OVT/ARM9-code collision).
     - `structurally_incompatible` — invalid header/CRC/FAT/overlay pointer, overlapping ARM9/FAT/OVT structures, shared modified/relocated ARM9 overlay IDs, or multiple OVT structural relocations (DSVEdit-style multi-overlay collisions). Blocked cleanly before boot without altering the base ROM or saves.

---

### Offline Diagnostic CLI

Inspect the clean USA ROM or audit any patch order offline (reproducible JSON + Markdown reports containing only hashes and structural metadata, never copyrighted ROM data):

```powershell
python tools/mod_audit.py --base "..\Roms\Castlevania - Dawn of Sorrow (USA).nds"
python tools/mod_audit.py --base "..\Roms\Castlevania - Dawn of Sorrow (USA).nds" --patch patchA.xdelta --patch patchB.ips --json-out audit.json --md-out audit.md
```

Note: VCDIFF patches using secondary compression (DJW/LZMA) require `runtime/xdelta3.exe` (packaged in releases via `#50`) or `xdelta3` in `PATH`.

---

### `F1 -> Mods & Campaigns` UI Integration

- **Preview Card Indicators:** Displays three independent flags per entry: **Import Support** (`Installed` / `Not Installed`), **Creator Permission** (`Official Retail Baseline` / `Author Authorized Slot` / `User Manual Slot` / `User-Supplied Local Patch`), and **Tested Status** (`Verified` / `Unverified`).
- **Structural & Overlay Diagnostics Card:** Shows live active `ConflictEngine` state plus the last `dos_mod_build_rom_from_registry` structural verdict badge (`clean` / `compatible_with_warnings` / `conflicting` / `structurally_incompatible`) and diagnostic findings.

---

### Compatibility Matrix Status (`#67`)

| Configuration | Import / Permission | Structural Audit / Notes | Gameplay Sign-off |
| --- | --- | --- | --- |
| Clean USA `ACVE` baseline | Built-in (`Verified`) | Verified `clean` against real USA dump (`67,108,864 B`); covered by C++/Python regressions | Verified baseline |
| PT-BR v1.1 alone | `Author Authorized Slot` (`cdos-traducao-ptbr#1`) | DSVEdit-added overlay pattern detected as `compatible_with_warnings` | Preflight + ongoing playtest (`#64`) |
| Voice Restoration alone | `User Manual Slot` | Unverified in-game; user-supplied local `.xdelta` | Manual playtest pending |
| PT-BR v1.1 + Voice Restoration / Dawn of Dignity / No Magic Seals | Modular stack slots | Structural overlap & OVT check runs pre-boot; manual adaptation flagged if dual-OVT/overlay clash occurs | Manual combination playtest pending |
| Clean-room synthetic conflict cases | Unit fixtures (`dos_nds_rom_audit_test`, `test_mod_audit.py`) | Clean disjoint stack, FAT overlap, shared overlay ID collision, dual OVT relocation, corrupt FAT entry | Automated C++ & Python tests pass |

---

<a id="português-br"></a>

## Português (BR)

### Visão Geral

O projeto combina **validação declarativa de política** (`ConflictEngine` em `dos_mod_registry.{h,cpp}` e `tools/mod_resolver.py`) com **inspeção estrutural do binário Nintendo DS** (`dos_nds_rom_audit.{h,cpp}` e [`tools/mod_audit.py`](../tools/mod_audit.py)) antes do boot ou da troca de ROM em memória.

> [!IMPORTANT]
> **Importar != Dar Boot != Gameplay Validada.** Passar na auditoria estrutural garante cabeçalho NDS válido, CRC-16/MODBUS (`0x15E..0x15F`), seções ARM9/ARM7/FNT/FAT dentro dos limites e ausência de colisão estrutural em overlays. Isso **não** comprova compatibilidade completa de eventos, diálogos ou áudio em todo o jogo.

### Classificações Estruturais

- `clean` — estrutura íntegra, zero bytes sobrepostos e escritas disjuntas em FAT/dados.
- `compatible_with_warnings` — zero sobreposições e estrutura íntegra, porém com alteração em ARM9/ARM7, expansão da ROM ou ajuste único na tabela de overlays (requer playtest).
- `conflicting` — colisão de bytes de dados ou arquivo FAT compartilhado fora das regiões críticas de código/tabela.
- `structurally_incompatible` — cabeçalho/CRC/FAT/overlay inválido, colisão direta em ARM9/FAT/OVT, overlay ARM9 modificado por múltiplos patches ou múltiplas realocações de OVT (ex.: conflitos estilo DSVEdit). Bloqueado com segurança antes do boot, preservando ROM original e saves isolados.
