# Notas de Sessão (Fatia P0 — Interop de Saves `#72` + Auditoria QA/Sec `#73`)

## Feito
- **Interop de Saves `.sav` / `.dsv` (`#72`):**
  - `ndsrecomp/runner/src/battery_save.{h,cpp}` + `io.{h,cpp}`: leitura, validação exata (8.192 B `.sav` ou 8.314 B `.dsv` terminado em `"|-DESMUME SAVE-|"`), gravação `.dsv` e `nds_io_replace_cartridge_save`.
  - `ndsrecomp/runner/src/{dos_i18n,dos_imgui_menu,frontend}`: botões `Importar Save (.sav/.dsv)...` e `Exportar Save (.sav/.dsv)...` na aba `Início` do menu `F1`, com backup automático em `{data}/backups/` antes de sobrescrever o EEPROM ativo e soft reset ao vivo.
  - `tools/save_interop.py` + `tests/test_save_interop.py` + `tests/battery_save_test.cpp`: CLI offline + cobertura automatizada C++/Python.
- **Segurança e Auditoria P0 (`QA-003`, `SEC-003`, `SEC-004`, `#73`):**
  - Corrigidos todos os 5 alertas `zizmor` (`persist-credentials: false` em `ci.yml`/`feature-status.yml` e `cooldown` de 7 dias em `dependabot.yml`).
  - Validado ZIP `v1.3.1` (`rbs_artifact.py`), manifesto `recomplauncher.json` (`50` opções / `36` chaves INI) e mídia (`prepare_media_assets.py`); atualizados `quality/features.json` (`SAVE-005`, `SAVE-006`, `QA-003`, `SEC-003`, `SEC-004`) e o painel SVG.

## Falta / Próximos passos
- **Fatia 2 (P1):** Probe de RAM ao vivo (`slot01.nss` / `slot02.nss`) + Sistema de Cards/Glifos Gráficos (`#65`) + Cheat Manager no `F1` (`#37`).
- **Fatia 3 (P1):** Detector avançado de conflitos de mods e overlays (`#67`).
- **Pendências contínuas:** Playtest de campanha tardia para promover *Widescreen 2D* (`#72`) e validação no app externo RecompLauncher (`#73`).
