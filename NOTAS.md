# Notas de Sessão (Fatia 2 P1 — UI em Cards & Glifos `#65` + Cheat Manager `#37`)

## Feito
- **Piloto UI Design System & Glifos Vetoriais de Controle (`#65`, `INPUT-005`):**
  - `ndsrecomp/runner/src/dos_ui_widgets.{h,cpp}`: cards (`DosUiBeginCard`, `DosUiSelectionCard`, `DosUiStatusCard`), seções recolhíveis, layout responsivo (1/2 colunas) e glifos gráficos via `ImDrawList` (PlayStation, Xbox, Nintendo e teclas) em `Início`, `Tela & Layout`, `Controles`, `Cheats` e no rodapé do menu `F1`.
- **Cheat Manager no `F1` (`#37`, `CHEAT-001..003`):**
  - `ndsrecomp/runner/src/dos_cheats.{h,cpp}` + `tests/dos_cheats_test.cpp`: catálogo com 9 cheats verificados na RAM USA (`ACVE`) (HP/MP Infinito, HP/MP Max 999, Sorte 99, Status 99, Ouro Max, 2x EXP, +10k Ouro), perfis rápidos, restauração limpa ao desativar, guarda de modo de jogo (`0x02`/`0x0A`), editor customizado 8/16/32-bit e persistência JSON em `{data}/saves/dos-cheats.json` (incluída em `recomplauncher.json`).
- **Qualidade & Segurança:** `SEC-003` promovido para `documented_verified` (`0` alertas CodeQL/`zizmor` + `0` Dependabot na `main` pós-PR #82); `Cheat Manager` elevado de `0%` para `100%`.

## Falta / Próximos passos
- **Fatia 3 (P1):** Detector avançado de conflitos de mods e overlays (`#67`).
- **Pendências contínuas:** Expandir cards `#65` para abas restantes + teste visual `480x320` interativo; playtest tardio do Widescreen 2D (`#72`) e validação no app externo RecompLauncher (`#73`).
