# Roadmap — Castlevania: Dawn of Sorrow: Recompiled (ACVE)

## Active engineering roadmap — 2026-11-29

> **Branch safety / current status (2026-11-29):** this is the legacy `development` branch. Before this documentation-only update it was 4 commits ahead and 50 behind `main` (`33a6991`). Historical sections below describe older builds, not the current public release or permission to distribute old bundled mods. Current release documentation is on [main](https://github.com/Neguchads/cdos-nintendods-recomp/tree/main). Follow #72 and #73: do not merge, reset, force-push, or open a public PR from unreviewed legacy content. Audit provenance and obtain separate authorization for clean-source adoption first. No runtime changes or test results are claimed.

- [Interactive project portal](docs/project-portal.html) — download/open locally in a browser (GitHub's file viewer does not execute JavaScript).
- [Engineering plan and audit](docs/PROJECT_ENGINEERING.md) — source references, proposed architecture, priority gates and QA.
- [Portal maintenance contract](docs/PROJECT_PORTAL.md) — data, components, accessibility and evidence rules.
- [Current main feature assurance](https://github.com/Neguchads/cdos-nintendods-recomp/blob/33a699174d9aa401fcb66dafb0cd7aea5ad19d2b/docs/FEATURE_STATUS.md) and [native UI proposal](https://github.com/Neguchads/cdos-nintendods-recomp/blob/33a699174d9aa401fcb66dafb0cd7aea5ad19d2b/docs/UI_DESIGN_SYSTEM.md).

### P0 — Safe development baseline
Audit the four legacy-exclusive commits and their provenance; identify approved changes, plan a clean integration from current main, preserve security and creator-respect cleanup. No merge/reset or public PR from legacy content until separately authorized.

- [ ] Inventory exclusive commits and patch provenance
- [ ] Review security and licensing differences
- [ ] Obtain authorization for clean-source adoption

**Exit gate:** Reviewed integration plan and verified clean baseline. Tracking: [#72](https://github.com/Neguchads/cdos-nintendods-recomp/issues/72), [#73](https://github.com/Neguchads/cdos-nintendods-recomp/issues/73).

### P1 — Widescreen diagnostics and coordinate integrity
Trace OAM and GPU3D producers, viewport, room state, camera, hook preflight and actual object positions. Separate HUD anchoring from world coordinates.

- [ ] Reproduce left/right damage and drops
- [ ] Trace OAM 9-bit wrapping and offsets
- [ ] Verify narrow-room HUD policy

**Exit gate:** Deterministic transform tests plus gameplay evidence. Tracking: [#69](https://github.com/Neguchads/cdos-nintendods-recomp/issues/69), [#72](https://github.com/Neguchads/cdos-nintendods-recomp/issues/72).

### P1 — Entity lifecycle and rendering
Trace creation, update, culling and draw submission independently; preserve original gameplay timing, collisions and bosses.

- [ ] Investigate doors, ice, enemies and Manticore
- [ ] Audit 2D/3D/parallax paths and edge conditions
- [ ] Verify narrow rooms and boss framing

**Exit gate:** Documented before/after captures and behavior parity. Tracking: [#72](https://github.com/Neguchads/cdos-nintendods-recomp/issues/72).

### P1 — Context-aware original UI
Distinguish original game panels from the native F1 menu. Keep dialogue and soul panels continuous; hide nonessential secondary overlay only in appropriate contexts.

- [ ] Trace dialogue and soul notification state
- [ ] Implement and test viewport/UI policies
- [ ] Pilot shared native widgets on Windows

**Exit gate:** No fragmented panels, covered stats or lost touch input. Tracking: [#62](https://github.com/Neguchads/cdos-nintendods-recomp/issues/62), [#65](https://github.com/Neguchads/cdos-nintendods-recomp/issues/65), [#68](https://github.com/Neguchads/cdos-nintendods-recomp/issues/68), [#69](https://github.com/Neguchads/cdos-nintendods-recomp/issues/69), [#72](https://github.com/Neguchads/cdos-nintendods-recomp/issues/72).

### P1 — Save interoperability and mod compatibility
Validate 8192-byte raw EEPROM saves, profile paths, failure handling and authorized local patch combinations. No redistribution or universal compatibility claims.

- [ ] Test raw save import/export and backup
- [ ] Verify PT-BR hook mismatch and fallback
- [ ] Compare authorized mod variants

**Exit gate:** Safe migration and reproducible compatibility evidence. Tracking: [#64](https://github.com/Neguchads/cdos-nintendods-recomp/issues/64), [#67](https://github.com/Neguchads/cdos-nintendods-recomp/issues/67), [#72](https://github.com/Neguchads/cdos-nintendods-recomp/issues/72).

### P2 — Campaign QA and distribution
Test full campaign, DX12/Vulkan, original/true wide and authorized profiles. Validate RecompLauncher package, manifest and clean install separately.

- [ ] Complete room and boss coverage
- [ ] Record evidence in feature assurance registry
- [ ] Verify release package and launcher integration

**Exit gate:** Reviewed campaign evidence; no automatic Beta promotion. Tracking: [#72](https://github.com/Neguchads/cdos-nintendods-recomp/issues/72), [#73](https://github.com/Neguchads/cdos-nintendods-recomp/issues/73).

### P3 — Independent platforms and extensions
Maintain Linux and Android as separate deliverables. Other managers and localization research retain their own trackers; do not expand gameplay scope before stability.

- [ ] Review platform-specific runtime evidence
- [ ] Continue authorized localization and terminology research
- [ ] Prioritize optional managers against stability

**Exit gate:** Per-feature and per-platform evidence; no implied release dates. Tracking: [#36](https://github.com/Neguchads/cdos-nintendods-recomp/issues/36), [#37](https://github.com/Neguchads/cdos-nintendods-recomp/issues/37), [#38](https://github.com/Neguchads/cdos-nintendods-recomp/issues/38), [#40](https://github.com/Neguchads/cdos-nintendods-recomp/issues/40), [#52](https://github.com/Neguchads/cdos-nintendods-recomp/issues/52), [#61](https://github.com/Neguchads/cdos-nintendods-recomp/issues/61), [#63](https://github.com/Neguchads/cdos-nintendods-recomp/issues/63), [#70](https://github.com/Neguchads/cdos-nintendods-recomp/issues/70), [#71](https://github.com/Neguchads/cdos-nintendods-recomp/issues/71).

No tasks above are marked completed. Historical roadmap follows.

---

**[English](#english) | [Português (BR)](#português-br)**

---

<a id="english"></a>

## English

### Done (Vertical Slice 1 — Bring-Up)
- Inspection and verification of the original USA ROM (`Castlevania - Dawn of Sorrow (USA).nds`, 64 MiB, CRC32 `135737f6`, SHA-1 `47530ff87e608f88105a314fdf36dc385f8dec94`).
- Project pipeline structured with `game.toml`, `tools/setup_toolchains.py`, `tools/prepare_rom.py`, `tools/build.py`, and `play.bat`.
- `RetroPortingToolKit/ndsrecomp` and `recomp-ui` isolated in sibling directories (`..\ndsrecomp` and `..\recomp-ui`).

### Done (Phase 2 — Native Execution of 49k+ Functions, DX12 & Modern Controls)
- Static promotion of `34` banks (`49,059` functions) into `generated/banks-promoted/`.
- Simultaneous keyboard mapping (`WASD + Arrows + Space = Jump (B)`), mouse input on the bottom touch screen for magic seals, and Xbox/PlayStation controller support.

### Done (Phase 3 — 60 FPS in Visible DX12 GPU Window + DXIL `ps_6_0`)
- Pre-compiled GPU fragment shaders in `dos_postprocess.frag.hlsl` -> `dos_gpu_shader_dxil.h`, automatic `SoftRenderer` outside `gl_top` (`0.00 ms` readback), and calibrated audio prebuffer (`kAudioStartFrames = 3072`).

### Done (Phase 4 — Dear ImGui `F1` Menu, 3-Screens Fix, In-Memory PT-BR, RecompLauncher & Multiplatform)
- **Dear ImGui v1.92.9b overlay menu (`F1`):** 6 tabs (*Home*, *Screen & Layout*, *HD Graphics*, *Audio*, *Controls*, *Performance & Dev*), full EN / PT-BR localization (`dos_i18n.{h,cpp}`), Latin Extended TrueType fonts (`0x0020..0x024F`), live GPU calibration (*Brightness*, *Contrast*, *Saturation*, *Vignette*), PiP size (`20..50%`), `VSync`, analog deadzone, pause/mute when unfocused, save states `1–5`, `.sav` backup, FPS Sparkline, and `F12` screenshot capture.
- **Permanent 3-screens bug fix:** suspend `SDL_SetRenderLogicalPresentation` while drawing ImGui and disable legacy `g_runtime_menu_surface` / `menu_texture`, leaving only the 2 real DS screens behind the overlay.
- **In-memory PT-BR translation (`--ptbr-patch`):** delta patch `mods/ptbr/dos-ptbr.dospatch` (`469,280 B`, `4,806` chunks, *romsportugues.com* T1.0) applied in RAM with live `EN <-> PT-BR` switching, paired with `dos_arm9`/`dos_arm7` banks generated with `--validate-live-bytes` (`59.86 FPS` in DX12 benchmark).
- **Dual DXIL + SPIR-V GPU Shaders & Multiplatform Configs:** `dos_gpu_shader_spirv.h` verified live on `vulkan-gpu` (`60.0 FPS`); `CMakePresets.json`, `tools/build_linux.sh`, and `android/` (Gradle/NDK/SDL3) structured and documented in [`docs/MULTIPLATFORM.md`](docs/MULTIPLATFORM.md).

### Done (Phase 5 — Public GitHub Release, RecompLauncher 1.0 SDK, Media Kit & Bilingual Docs)
- **Public GitHub repository (`Neguchads/cdos-nintendods-recomp`):** clean-room `.gitignore`/`.gitattributes`, **Dependabot** (`.github/dependabot.yml` for `github-actions` and `gradle` + security alerts/updates), and **GitHub Actions** (`.github/workflows/ci.yml` on Ubuntu + Windows + clean-room/shellcheck guards).
- **Full RecompLauncher 1.0 SDK & Official Media Kit:** upgraded [`recomplauncher.json`](recomplauncher.json) to named `inputs[game]` with verified USA dump (`CRC32: 135737f6`, `67,108,864` bytes), `config[0].new` (31 default INI keys), `looks`, `actions`, `system`, and `exit_codes`; generated complete artwork kit in [`assets/recomplauncher/`](assets/recomplauncher/) (`icon.png`/`icon.ico` `256x256`, `cover.png`/`cover.jpg` `600x900`, `hero.png`/`hero.jpg` `1920x620`, transparent `logo.png` `1000x500`, `wallpaper.png` `1920x1080`, `artwork.png` `1024x1024`, `catalog-entry.json`) and in-engine captures in [`assets/screenshots/`](assets/screenshots/).
- **Bilingual Documentation (`EN` -> `PT-BR`):** all project documentation (`README.md`, `docs/RECOMPLAUNCHER.md`, `docs/MULTIPLATFORM.md`, `docs/DECISIONS.md`, `docs/rom-analysis.md`, `ROADMAP.md`, `HANDOFF.md`, `NOTAS.md`) written in English first and Brazilian Portuguese second.
- **RecompLauncher `cwd = runtime/` Startup Fix (`v1.0.1`):** updated `recomplauncher.json` `start.args` to resolve `game.toml` and `mods/ptbr/dos-ptbr.dospatch` via `{install}` and `run/bios` via `{data}`, hardened `tools/package_recomplauncher.py` (`validate_manifest` path check + runtime staging ignore filters for `*.ndshp`, `*.jsonl`, `*.bmp`, `*.png`), and added unit tests covering both regressions.
- **Windows Standalone Launcher & Embedded Icon (`CastlevaniaDawnOfSorrow.exe`):** added native static Win32 GUI launcher (`launcher/launcher_win32.cpp`) and Windows resource script (`launcher/app_icon.rc`) built automatically at the end of `python tools/build.py build`, embedding `assets/recomplauncher/icon.ico` into both `CastlevaniaDawnOfSorrow.exe` and `runtime/nds_runner.exe` and bundling the launcher in Windows releases.
- **Native Mouse Combat Bindings, `Q`/`R` Defaults & Per-Key Clear (`F1` Controls):** added mappable mouse buttons (`Mouse Left` = Primary Attack `Y`, `Mouse Right` = Special Attack `A`, `Mouse Mid` = Dash `L`, plus `Mouse X1/X2`) alongside full touchscreen clicks (items, menus, Magic Seals), set `Q = L` and `R = R` natively in Key 1, and added per-key `X` clear buttons, **Clear All Mappings**, and **Restore Default Controls** in the `F1` menu.

### In Progress (Branch `development` — Phase 6: P0 Mod Importer, P1 Definitive+PT-BR & P2 Native Opening Player)
- **P0 (Done):** Pure-Python RFC 3284 VCDIFF & IPS decoder (`tools/vcdiff_ips.py`), mod bundle classifier/importer (`tools/import_mod_bundle.py`, `mods/catalog.json`), and NitroFS/overlay semantic diff (`tools/diff_dos_mods.py`, `mods/reports/definitive-vs-ptbr.json`).
- **P1 (Done):** Semantic Definitive Edition + PT-BR composer (`tools/compose_dos_mods.py` -> `mods/definitive/dos-definitive-en.dospatch` `615 KB` + `dos-definitive-ptbr.dospatch` `752 KB`), C++ `dos_mod_profile.{h,cpp}` runtime builder with isolated saves/savestates, `F1 -> Performance & Dev` Content & Mods UI, full RecompLauncher + standalone launcher wiring, and complete mod author credits in [`docs/CREDITS.md`](docs/CREDITS.md).
- **P2 (Done):** Native Windows Media Foundation + SDL3 opening video player (`runner/src/dos_intro_player.{h,cpp}`) playing `mods/intro/opening.mp4` (`640x480` 30fps H.264 + AAC, zero FFmpeg DLLs), skippable with any input, toggleable/replayable in `F1`, with safe fallback when missing.

### Planned (Optional / Future)
- Native compilation on a Linux/Steam Deck runner and Android NDK environment with prebuilt SDL3 libraries.
- Optional promotion of additional dynamic blocks if late-game castle areas record new coverage addresses via `play-profile.bat`.

[Back to top / Voltar ao topo](#roadmap--castlevania-dawn-of-sorrow-recompiled-acve)

---

<a id="português-br"></a>

## Português (BR)

### Feito (Fatia Vertical 1 — Bring-Up)
- Inspeção e validação da ROM USA original (`Castlevania - Dawn of Sorrow (USA).nds`, 64 MiB, CRC32 `135737f6`, SHA-1 `47530ff87e608f88105a314fdf36dc385f8dec94`).
- Projeto estruturado com `game.toml`, `tools/setup_toolchains.py`, `tools/prepare_rom.py`, `tools/build.py` e `play.bat`.
- `RetroPortingToolKit/ndsrecomp` + `recomp-ui` separados em `..\ndsrecomp` e `..\recomp-ui`.

### Feito (Fase 2 — Execução Nativa 49k+ Funções, DX12 & Controles Modernos)
- Promoção estática de `34` bancos (`49.059` funções) em `generated/banks-promoted/`.
- Mapeamento simultâneo `WASD + Setas + Espaço = Pulo (B)`, mouse na tela inferior para selos mágicos e controle Xbox/PlayStation.

### Feito (Fase 3 — 60 FPS em Janela Visível DX12 GPU + DXIL `ps_6_0`)
- Shaders GPU pré-compilados em `dos_postprocess.frag.hlsl` -> `dos_gpu_shader_dxil.h`, `SoftRenderer` automático fora de `gl_top` (`0,00 ms` readback) e prebuffer de áudio calibrado (`kAudioStartFrames = 3072`).

### Feito (Fase 4 — Menu Dear ImGui `F1`, Correção 3 Telas, PT-BR, RecompLauncher & Multiplataforma)
- **Menu gráfico Dear ImGui v1.92.9b (`F1`):** 6 abas (*Início*, *Tela & Layout*, *Gráficos HD*, *Áudio*, *Controles*, *Desempenho & Dev*), tradução completa EN / PT-BR (`dos_i18n.{h,cpp}`), fontes TrueType Latin Extended (`0x0020..0x024F`), calibração GPU ao vivo (*Brilho*, *Contraste*, *Saturação*, *Vinheta*), tamanho PiP (`20..50%`), `VSync`, zona morta do analógico, pausa/mudo em segundo plano, save states `1–5`, backup `.sav`, Sparkline FPS e screenshot `F12`.
- **Correção definitiva das 3 telas:** suspensão de `SDL_SetRenderLogicalPresentation` ao desenhar ImGui e desativação do caminho legado `g_runtime_menu_surface` / `menu_texture`, mantendo apenas as 2 telas reais atrás do overlay.
- **Tradução PT-BR em memória (`--ptbr-patch`):** patch delta `mods/ptbr/dos-ptbr.dospatch` (`469.280 B`, `4.806` blocos, *romsportugues.com* T1.0) aplicado em RAM com alternância ao vivo `EN <-> PT-BR`, aliado a bancos `dos_arm9`/`dos_arm7` gerados com `--validate-live-bytes` (`59,86 FPS` no benchmark DX12).
- **Multiplataforma & Shader Dual DXIL + SPIR-V:** `dos_gpu_shader_spirv.h` testado ao vivo em `vulkan-gpu` (`60,0 FPS`); `CMakePresets.json`, `tools/build_linux.sh` e `android/` (Gradle/NDK/SDL3) estruturados e documentados em [`docs/MULTIPLATFORM.md`](docs/MULTIPLATFORM.md).

### Feito (Fase 5 — Publicação GitHub, SDK 1.0 do RecompLauncher, Kit de Mídia & Docs Bilíngues)
- **Repositório Público GitHub (`Neguchads/cdos-nintendods-recomp`):** `.gitignore`/`.gitattributes` clean-room, **Dependabot** (`.github/dependabot.yml` para `github-actions` e `gradle` + alertas de segurança) e **GitHub Actions** (`.github/workflows/ci.yml` em Ubuntu + Windows + guarda clean-room e `shellcheck`).
- **SDK 1.0 do RecompLauncher & Kit de Mídia Oficial:** [`recomplauncher.json`](recomplauncher.json) atualizado para `inputs[game]` com dump USA verificado (`CRC32: 135737f6`, `67.108.864` bytes), `config[0].new` (31 chaves INI padrão), `looks`, `actions`, `system` e `exit_codes`; kit completo de artes gerado em [`assets/recomplauncher/`](assets/recomplauncher/) (`icon.png`/`icon.ico` `256x256`, `cover.png`/`cover.jpg` `600x900`, `hero.png`/`hero.jpg` `1920x620`, `logo.png` transparente `1000x500`, `wallpaper.png` `1920x1080`, `artwork.png` `1024x1024`, `catalog-entry.json`) e capturas reais em [`assets/screenshots/`](assets/screenshots/).
- **Documentação Bilíngue (`EN` -> `PT-BR`):** toda a documentação do projeto (`README.md`, `docs/RECOMPLAUNCHER.md`, `docs/MULTIPLATFORM.md`, `docs/DECISIONS.md`, `docs/rom-analysis.md`, `ROADMAP.md`, `HANDOFF.md`, `NOTAS.md`) organizada primeiro em Inglês e depois em Português (BR).
- **Correção de Inicialização no RecompLauncher com `cwd = runtime/` (`v1.0.1`):** `start.args` de `recomplauncher.json` atualizado para resolver `game.toml` e `mods/ptbr/dos-ptbr.dospatch` via `{install}` e `run/bios` via `{data}`, validação reforçada em `tools/package_recomplauncher.py` (bloqueio a caminhos relativos + exclusão de `*.ndshp`, `*.jsonl`, `*.bmp`, `*.png` no staging de `runtime/`) e novos testes unitários para ambas as regressões.
- **Executável Windows Standalone & Ícone Embutido (`CastlevaniaDawnOfSorrow.exe`):** launcher nativo Win32 GUI estático (`launcher/launcher_win32.cpp`) e recurso Windows (`launcher/app_icon.rc`) compilados automaticamente ao final de `python tools/build.py build`, embutindo `assets/recomplauncher/icon.ico` em `CastlevaniaDawnOfSorrow.exe` e `runtime/nds_runner.exe` e incluindo o executável no pacote Windows.
- **Cliques do Mouse em Combate, `Q`/`R` Nativos & Limpar por Tecla (`F1` Controles):** botões do mouse mapeáveis (`Mouse Left` = Ataque Padrão `Y`, `Mouse Right` = Ataque Especial `A`, `Mouse Mid` = Dash `L`, além de `Mouse X1/X2`) mantendo cliques na tela inferior (itens, menus, selos mágicos), `Q = L` e `R = R` nativos na Tecla 1, botão `X` para limpar por tecla, **Limpar Mapeamento** e **Restaurar Padrão** no menu `F1`.

### Em andamento (Branch `development` — Fase 6: P0 Importador de Mods, P1 Definitive+PT-BR & P2 Player Nativo de Abertura)
- **P0 (Feito):** Decodificador VCDIFF (RFC 3284) e IPS em Python puro (`tools/vcdiff_ips.py`), importador/classificador de pacotes (`tools/import_mod_bundle.py`, `mods/catalog.json`) e diff semântico NitroFS/overlays (`tools/diff_dos_mods.py`, `mods/reports/definitive-vs-ptbr.json`).
- **P1 (Feito):** Compositor semântico Definitive Edition + PT-BR (`tools/compose_dos_mods.py` -> `mods/definitive/dos-definitive-en.dospatch` `615 KB` + `dos-definitive-ptbr.dospatch` `752 KB`), builder C++ `dos_mod_profile.{h,cpp}` com isolamento de saves/savestates, seção Conteúdo & Mods em `F1 -> Desempenho & Dev`, integração completa no RecompLauncher e launcher standalone, e créditos completos em [`docs/CREDITS.md`](docs/CREDITS.md).
- **P2 (Feito):** Player nativo de abertura Windows Media Foundation + SDL3 (`runner/src/dos_intro_player.{h,cpp}`) reproduzindo `mods/intro/opening.mp4` (`640x480` 30fps H.264 + AAC, sem DLLs de FFmpeg), pulável por qualquer tecla/clique/botão, configurável/reproduzível no `F1` e com fallback seguro quando ausente.

### Planejado (Opcional / Futuro)
- Compilação nativa em runner Linux/Steam Deck e Android NDK em máquina ou workflow com bibliotecas SDL3 pré-compiladas.
- Promoção opcional de futuros blocos caso sessões em áreas muito avançadas do castelo registrem novos endereços nos manifestos de cobertura (`play-profile.bat`).

[Voltar ao topo / Back to top](#roadmap--castlevania-dawn-of-sorrow-recompiled-acve)


## P0 governance follow-up — 2026-11-29

The [baseline audit](docs/DEVELOPMENT_BASELINE_AUDIT.md) records all five previously exclusive commits and explicitly rejects blind legacy integration. [Governance proposal](GOVERNANCE.md) and English issue/PR templates are staged on legacy development; public defaults and branch protection are unchanged. Main's creator-respect policy and package guards must be preserved. Next: obtain explicit approval for clean-source adoption, then apply the reviewed documentation/templates and enable non-release quality gates on the reconciled baseline. No runtime or release changes.
