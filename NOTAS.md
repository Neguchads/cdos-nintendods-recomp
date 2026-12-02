# Notas de Sessão (`v1.4.0` — Interop `.sav`/`.dsv`, UI & Glifos, Cheat Manager & Auditoria de Overlays)

## Feito
- **Fatia 1 P0 (`#72` `.sav`/`.dsv` + `#73` / `QA-003` / `SEC-003` / `SEC-004`, PR #82 mergeado):** Interop completo de saves, zero alertas `zizmor`/Dependabot abertos e pacote `v1.3.1` auditado.
- **Fatia 2 P1 (`#65` Piloto UI & Glifos + `#37` Cheat Manager, PR #83 mergeado):** Cards responsivos, glifos vetoriais de controle e motor de cheats USA `ACVE` em 100% (Issue `#37` fechada).
- **Fatia 3 P1 (`#67` Detector Avançado de Overlays & Conflitos, `MODS-008`):**
  - `ndsrecomp/runner/src/dos_nds_rom_audit.{h,cpp}` + `tests/dos_nds_rom_audit_test.cpp`: parser estrutural de cabeçalho NDS, CRC-16, FNT, FAT e tabelas de overlays ARM9/ARM7 integrado em `dos_mod_registry.cpp` com bloqueio seguro pré-boot e cards/indicadores no `F1 -> Mods & Campanhas`.
  - `tools/mod_audit.py` + `tests/test_mod_audit.py`: auditoria offline CLI (verificada `clean` na ROM USA `ACVE` real e em fixtures clean-room DSVEdit/overlay) + `docs/MOD_COMPATIBILITY_AUDIT.md`.

## Falta / Próximos passos
- **Validações manuais em gameplay (externas / longo prazo):**
  - Playtest completo mid/late-game do Widescreen 2D (`#72`) usando importador `.sav`/`.dsv`.
  - Matriz manual de combinações de mods de terceiros no gameplay (PT-BR + Voice Restoration / Dawn of Dignity / No Magic Seals — `#67`).
  - Migração das abas restantes do `F1` e captura interativa multi-backend em `480x320` (`#65`) + build no app externo RecompLauncher (`#73`).
