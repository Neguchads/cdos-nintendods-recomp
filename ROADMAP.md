# Roadmap — Castlevania: Dawn of Sorrow: Recompiled (ACVE)

## 2026-12-21 — Three-branch sync and open PR gates

- [x] Merge branch-governance PR #103 into `development` after the exact-head workflows passed; define permanent `main`, `development` and `tests` branches.
- [x] Create `tests` from merged `development`; synchronize local `main`, `development` and `tests` refs. Preserve the unique local branch backup as an annotated tag before removing that branch.
- [x] Archive the obsolete `test/v1.0.2-pr15` ref as `archive/test-v1.0.2-pr15-2026-12-21` (unique packaging test script retained) and remove the old remote branch.
- [x] Retarget PR #101 to `development`; its five workflows pass on `b71b1cb`.
- [ ] Fix and verify the gameplay horizontal-band defect; obtain review before merging #101.
- [ ] Complete #102's Windows/save/RecompLauncher/runtime-updater acceptance work before merge; do not claim compatibility from synthetic checks alone.
- [ ] Owner/admin: configure protection for `tests` through the approved workflow; GitHub currently reports this branch is not protected. Open PR-head refs and automation/release infrastructure refs remain outside the three permanent source branch set.
- **Current branch heads:** `main` `d771d43`; `development` and `tests` `d2cb65b`; current feature head is pushed to #101 and its exact-head checks are pending. `audit-gemini.md` remains local and untracked.

## 2026-12-20 — Release readiness checkpoint

- **Branch alignment:** local feature branch `fix/auto-hide-bottom-screen-and-widescreen` is at `b71b1cb` and tracks the same GitHub head. Local `main` (`d771d43`) and `development` (`835b476`) are synchronized with origin; `development` is 26 commits ahead by design. Preserve `docs/workspace-development-guide-backup` because it contains unique work.
- **PRs:** #101 is open against `main`; all five checks pass on `b71b1cb`, with no review submission. #102 and #103 remain drafts against `development`. Keep their scopes separate.
- **Release:** the public stable version remains v1.4.1. No new release or RecompLauncher listing update occurred. PR #101 contains the homepage and catalog documentation refresh, but it is not live on default `main` until merge.
- **Blocking defect:** the user's gameplay build still shows horizontal bands. The root cause is not verified, and historical save-room captures do not cover the current reproduction. Do not publish stable v1.4.2 until fixed and verified against an exact build.
- **Active dependency work:** the adjacent pinned `ndsrecomp` framework checkout has local modifications and a detached visual-debug worktree. Preserve both; wait for that work to settle before regenerating this repo's patch series or making a release build from it.
- **Next:** inspect the completed framework diff, synchronize its reviewed changes into the project patch series, run relevant clean-room/native/package checks, resolve the banded scene using provided capture evidence without opening the game here, then finish review, merge, exact-main RBS build and RecompLauncher update.

## 2026-12-12 — Release and branch coordination

- **Branch baseline verified:** local `main`, `development` and `fix/auto-hide-bottom-screen-and-widescreen` match their GitHub refs. `development` is 26 commits ahead by design. PR #101 targets `main`; #102 and #103 target `development`. Do not merge development wholesale into main or delete the local-only workspace-guide backup branch before reviewing its unique content.
- **Homepage/catalog documentation:** aligned with v1.4.1 and pushed to PR #101 in `e88e8db`; that commit's CI, security and quality workflows passed. RecompLauncher publication still requires an authenticated update of the existing listing after an exact release asset is public.
- **Release blocked:** the user's test build still shows gameplay bands. The current PR's past runtime images do not prove the new reproduction is fixed. Keep the public stable release at v1.4.1 until the visual bug is fixed and verified, #101 is reviewed and merged, the v1.4.2 planning PR is regenerated against current `main`, and an exact-main RBS release build passes. PR #102 save-compatibility QA and PR #103 documentation review stay independent gates on `development`.
- **Next:** preserve no-game/no-screen constraint. Capture the paired raw 3D layer with user-provided artifacts when available; diagnose and fix the actual renderer defect; then verify gameplay/save room, update PR #101, and resume the release pipeline.

## 2026-12-07 — Widescreen background regression

- **Status (updated 2026-12-12):** The user recording was inspected offline (31.53 s): dark horizontal gaps appear in the two-screen room around 00:05, and a one-screen room appears around 00:30. The isolated QA run logged through frame 69,103 in room `0x022EA578`; CSV state is two-screen, `wide_active=1`, camera `0..170`, with no logged anomalies. Extracted 256x192 GP2D frames from the widescreen save contain the gaps before presentation filtering, so ScaleFX is not the sole source. They are not a native 4:3 baseline because the save was captured during widescreen play. **Correction:** the offline BG2 decoder treated raw text-BG index 0 as black, but `gpu2d.cpp` treats index 0 as transparent; the generated black BG2 image does not prove that layer draws black. BG0 is configured as 3D. The serialized native 3D display frame has 2,193 vertices and 546 polygons, with projected bounds across nearly all sampled rows. This argues against empty whole scanlines but cannot establish actual pixel coverage or rule out texture/alpha errors. Added a paired raw RGBA 3D PNG to Ctrl+F12 and metadata in `runner/src/dos_debug_capture.cpp` in the pinned runner checkout; `nds_runner` Release compiled successfully (exit 0) and replaced the runner in `CDOS-Build-Test/runtime`, with the previous binary backed up and SHA256SUMS updated. No game was launched or runtime capture tested. Root cause and visual correction remain open.
- **Next:** The owner can use the local package to capture `_gpu3d.png` alongside the composite and JSON. Use those files to identify the faulty renderer layer, implement the actual correction, and verify gameplay plus a save room from supplied captures. Preserve the staged runner worktree and QA save. Do not launch the game or interact with the desktop.
- Evidence: `logs/verification/20261207-cdos-room-render/verification.md`.

## 2026-12-05 — Reproducible QA scenarios and room navigation

**Status** — Planned. The current test build is `../CDOS-Build-Test/CastlevaniaDawnOfSorrow.exe` at `4e3f7f2`, with separate saves and the existing F1 Save/Load actions.

1. Add **F1 → Performance & Dev → Test Scenarios**. Start with named scenarios that use the existing native savestate loader. Record the issue, game revision, ROM/profile identity, room, progression, reproduction steps and expected result. Refuse mismatched state identities and use a separate QA save directory.
2. Add **Go to Room** after scenario loading works. Choose the progression preset, area, room and a valid entrance. Use the game's room transition to initialize room data, camera and entities. For a story event or boss phase, load the appropriate scenario state first. Use [DSVEdit Test Room](https://github.com/LagoLunatic/DSVEdit#building-a-rom-with-your-changes) as a reference for room entry.
3. Run focused same-scene comparisons at native 256×192 and wide 342×192. Keep inputs, camera position, profile and renderer stable. Save the captures and diagnostic JSON via Ctrl+F12. Store user-supplied ROMs and saves locally.

| Scenario | Reproduction and acceptance |
| --- | --- |
| Magic Seals | Load immediately before the seal opens. Trace the same targets with the mouse at both widths. Exercise the persistent F1 skip option and confirm the boss sequence advances and the door unlocks. |
| #100 | Create separate states for the reported map glitch and Balore's blue crystals. Repeat the same movement or crystal interaction in both viewports. |
| #72 | Save immediately before crossing a room edge, triggering a dialogue or collecting a soul. Compare the same event for disappearance, panel fragmentation and misplaced effects. Extend coverage as concrete regressions are reproduced. |
| #81 and #99 | Verify the R3/F3 screen-swap binding with a physical controller and check that it produces no unintended guest B input. Check the bottom-screen auto-hide setting in the menu. |

## 2026-12-05 — Magic Seal mouse input, F1 skip option and test Release

- **Status:** implementation held at the 82% Codex quota checkpoint. Game branch `fix/auto-hide-bottom-screen-and-widescreen`, HEAD `4e3f7f2`. The prior widescreen runner is installed. No Magic Seal source edits, builds, or packages were made.
- **Local test package:** `../CDOS-Build-Test/CastlevaniaDawnOfSorrow.exe` is ready to run with widescreen enabled, automatic USA ROM discovery and separate saves. It contains the verified widescreen build at `4e3f7f2`. The Magic Seal changes remain pending.
- **Requested checks:** reproduce touch alignment in a Magic Seal sequence at 342×192 with the mouse, exercise the same targets after fixing screen-to-touch mapping, verify the persisted opt-in F1 option and a boss progressing after the seal is skipped. Package and verify a local Windows Release for the owner.
- **Starting points:** inspect `runner/src/frontend.cpp` and `runner/src/screen_layout.h` for bottom-screen touch mapping. `runner/src/dos_mod_registry.cpp` mentions an existing No Magic Seals add-on. Inspect its registry and implementation before choosing the in-game toggle path.
- **Resume:** check quota, then run `git status --short --branch` in the game checkout and `rg -n -i 'no magic seals|magic.seal|touch' mods ../ndsrecomp/runner/src` for a focused inventory. Use the existing detached visual-debug framework checkout for the last local runner build.

## 2026-12-05 — Widescreen menus, gameplay and visual debug (PR #101)

- **Delivered:** branch `fix/auto-hide-bottom-screen-and-widescreen` at `4e3f7f2`. PR #101 is open with eight game captures. The normal local launcher uses the verified runner and the previous executable is backed up.
- **Evidence:** the six menu screens and a real save room filled the 342×192 viewport. Verified centered prologue, intro playback, live ZIP, shortcuts and the official GitHub form. Boss fallback passed the room fixtures. GitHub attachments are added in the browser from the files selected by the runner.
- **Checks:** Windows CTest 7/7, Linux source 5/5, packaging 16/16 and staged source secret scan clean.
- **Accepted bug-report workflow:** the game opens the official GitHub form with title, version and description filled in, then selects the PNG and JSON in Explorer. The owner accepted attaching both files in the browser before submitting.
- **Public release checkpoint:** the owner requested publication after merging PR #101. At `4e3f7f2` the PR is mergeable but blocked. The required Clean-Room Guard job failed because `patches/ndsrecomp-local.patch` is 3,046,420 bytes, over the existing 2 MiB per-file limit. Native source tests passed. The 89% Codex quota checkpoint stopped implementation. Neither merge nor publication occurred. At resume, preserve the clean-room gate and make the framework source portable under the size limit, then verify the reconstructed patch and rerun the local and PR checks before publishing a verified build from the merged revision.
- **Patch split checkpoint:** owner authorized splitting the runner patch. At 94% Codex quota, implementation stopped before source changes. Measured disjoint Git file sections: runtime 2,061,704 bytes, tests 129,153 bytes, third-party 855,563 bytes. Separate runtime video/input as well if practical to leave room for follow-up work. Resume with `git status --short --branch` and `rg -n "ndsrecomp-local\\.patch" .github tools`. Update CI, native-source tests and the RBS reverse-apply guard together. From the pinned upstream, apply the ordered patches and compare the resulting tree with the current monolithic patch before pushing. Publish only after merge and artifact validation.
- **Patch split delivered:** commit `fc008a8` pushed to PR #101. Four patches below 2 MiB reproduce Git tree `94250f5b9cf188dedc100ab6fe0aa95c12bc99da` from the pinned upstream, identical to the former monolithic patch. Reverse apply and the local clean-room tracked-file checks passed. The Clean-Room Guard and native source CI passed on fc008a8. At 100% quota, CodeQL analysis was still running and the PR was open without a recorded approval. No merge or publication yet. Resume with `gh pr checks 101 -R Neguchads/cdos-nintendods-recomp` and follow the existing review and release gates.
- [Verification record](logs/verification/20261205-cdos-widescreen-debug/verification.md)


**[English](#english) | [Português (BR)](#português-br)**

---

<a id="english"></a>

## English

### Automata v1.2 candidate — 2026-12-02

The v1.1 governance PR #90 was reconciled with v1.4.1 and merged at `8c0cf49490b2657c217e545efd5f4b72ba9c672c`; all five candidate workflows and four post-merge workflows passed. The real maintainer-operated three-task cycle acquired the lease, reserved each task, reconciled #90, synchronized the observed v1.4.1 metadata, merged and verified the tree, and released the lease ([state journal](https://github.com/Neguchads/cdos-nintendods-recomp/commit/9ab392d539c8a69418646e878b0b5efb363e0fab)). This is not evidence of a scheduled autonomous merge or an independently downloaded v1.4.1 ZIP. The v1.2 engine adds deterministic planning, evidence and transitions without game changes; activate only after exact candidate CI, merge and post-merge checks. See [v1.2 engine](docs/automation/V1_2_ENGINE.md). Preserve the eight modules, hourly adaptive mode, maximum three tasks, development-only integration, human QA and existing administrative settings.

### Autonomous maintainer v1.1 — 2026-12-02

The maintainer-authorized hourly adaptive task preserves eight modules, at most three bounded tasks, and development-only integration. [Governance](GOVERNANCE.md), [operational protocol](docs/automation/OPERATIONAL_PROTOCOL.md), [state](docs/automation/STATE.md), [quality gates](docs/automation/QUALITY_GATES.md) and [execution log](docs/automation/EXECUTION_LOG.md) govern all cooperating agents. PR #90 is reconciled with the latest development, including #97 release license notices. Public v1.4.1 is observed; its reported ZIP digest is metadata, not a fresh independent archive verification. #73/#81/#80/#72 human QA remains open. No administrative changes; branch protection is now reported enabled, detailed rules inaccessible. v1.2 requires verified v1.1 cycle and current gates first. No feature expansion or main promotion.

### Consolidation & Post-v1.4.0 Fixes — 2026-12-02

- [x] PR #88 merged into `development` (`2213cca`): ROM-free C++ source gate in GitHub CI + prologue native fallback unit test.
- [x] PR #89 merged into `development` (`855334b`, `#73`): verified `v1.4.0` ZIP SHA-256 (`7e236f6c703be6ab79eb6659e796508a03fee802f84cdcd6eeb695420524764d`), sidecar, allowlist, and manifest (`docs/qa/V1_4_0_DISTRIBUTION_AUDIT.md`).
- [x] PR #87 merged into `development` (`03f49c4`, `#81`): opt-in controller screen-swap (`F1 > Controls > Swap screens (F3)`) verified in CI and Windows runner build + CTest.
- [x] **#80 (Widescreen Intro Story Crawl)**: isolated priority-0 `BG2` (`0x4E08` < `prio3d=1`, `WIN0` clip) vs world `BG2` (`0x4E0A`); added `nds_gpu2d_adaptive_wide_bg_eligible` in `gpu2d_window.h`/`gpu2d.cpp`, unit test in `gpu2d_window_test.cpp`, and verified visually at `342x192` headless capture.
- [x] **#65 (All 8 F1 Tabs on Shared Cards)**: migrated all 20 remaining sections across Graphics, Audio, Controls, Mods, and Performance onto `dos_ui_begin_card`/`dos_ui_end_card` with `same_line_if_fits` / `responsive_w` narrow-viewport wrapping.
- [x] **v1.4.0 Dashboard & Docs Sync**: updated `quality/features.json` (`baseline_release: "v1.4.0"`), regenerated `assets/dashboard/*.svg`, and fixed stale `README` tab count (`8 tabs`).

### Consolidated Pending Backlog (Post-v1.4.0)

#### A. Manual Windows / Hardware / Campaign QA (cannot be closed by synthetic tests alone)
- [ ] **#72 (`DISPLAY-004` Beta -> Verified):** Investigate initial Skeletons & Peeping Eyes spawn at Lost Village entrance and complete full start-to-credits campaign playtest (USA + PT-BR, DX12/Vulkan, bosses, ice blocks, dialogues, native `.sav`/`.dsv` file dialogs).
- [ ] **#73 (`DIST-002`):** Clean installation, update/rollback, and save-migration smoke test in the external Windows **RecompLauncher** GUI app on a legal USA ROM.
- [ ] **#81:** Physical Xbox / PlayStation / Nintendo gamepad test (`Back`/`L3`/`R3` swap preserving guest `SELECT`, hold/release, reconnect, remap conflict, INI persistence).
- [ ] **#80:** Interactive DX12/Vulkan live-window confirmation of the fixed Prologue Story Crawl.
- [ ] **#65:** Interactive visual check of all 8 `F1` tabs at `480x320` and `640x480` in a live Windows window + multi-backend (`Direct3D 12` / `Vulkan`) check.
- [ ] **#67:** Real-world stacked multi-mod end-to-end playtest matrix with user-supplied ROM patches.

#### B. Medium-Term Product & Quality Backlog
- [ ] **#38:** Advanced Custom Music Manager features.
- [ ] **#36:** HD Texture Dumping / Replacement pipeline.
- [ ] **#40:** European multi-language support.
- [ ] **#70:** Ongoing CI / quality / security hardening.
- [ ] **#43:** Creator outreach wait state (no bundling or code action on `@OerstedLAL` mods without explicit author authorization).
- [ ] **Patch headroom watch:** `patches/ndsrecomp-local.patch` is at ~`1.97 MB` (`1,969,338 B`) vs `2,097,152 B` (2 MiB) CI cap (`127,814 B` remaining) — plan upstream sync or modularization before large C++ additions.

#### C. Cross-Platform Ports (Long-Term)
- [ ] **#63:** Native Linux / Steam Deck build and validation.
- [ ] **#52:** Native Android ARM64 build, touch/lifecycle, and validation.

#### D. Local Environment Cleanup (Optional — Pending User Confirmation Only)
- Untracked `logs/`, `performance-20261201-*.jsonl`, two temporary coverage JSONs in `..\Roms\` (`195825` / `195827`), 14+ old merged local branches, and extra worktree `D:/IA/Projects/cdos-playtest-docs`. User personal files (`mods/music/cvgba3rmx_*.wma`) remain untouched.

[Live feature inventory and progress dashboard](docs/FEATURE_STATUS.md) · [Quality methodology](docs/FEATURE_ASSURANCE.md). The catalog does not replace the roadmap or close pending issues.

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

### Done (`v1.1.0` on `main` — PRs #15, #17, #21, #22)
- **PR #22 (RBS & Quality Gates):** Local incremental Windows build profiles (`Build.ps1`, `tools/rbs*.py`), ZIP allowlist + SHA-256 verification (`tools/rbs_artifact.py`), `CHANGELOG.md`, `docs/RBS.md`.
- **PR #15 (P0/P1/P2):** RFC 3284 VCDIFF & IPS decoder, Definitive Edition + PT-BR semantic composition (`dos-definitive-en.dospatch` / `dos-definitive-ptbr.dospatch`) as the verified default baseline, isolated saves, and opt-in native Windows Media Foundation intro player (`mods/intro/opening.mp4`, never bundled in public releases).
- **PR #17 (Stages 16A–16D — Experimental/Unverified Mods & Randomizer):** Declarative [`mods/registry.json`](mods/registry.json), 3-state `ConflictEngine` (`verified` / `unverified` / `incompatible`), power-of-two cartridge padding for expanded ROMs, *Eternity of Sorrow 1.2* (`unverified`, ~60 FPS boot/perf proven), *Albus Mode* (`unverified`, known inverted movement bug tracked in Issue #19), *Model ZX* / *Model Omega* (`unverified`), Native C++ Seed Mutator (`unverified`, non-progression regular enemy stats/drops), and `dsvrandom` importer (`tools/import_dsvrandom.py`).
- **PR #21 (Issues #16 Custom Music & #7 Widescreen 2D):**
  - **Custom Music (Verified):** Native `.wav` / `.mp3` / `.ogg` decoders (zero external DLLs), all 30 BGM tracks (`00..29`), selective Nitro SDK 2.x PXI `MUTE_TRACK` silencing (`DS BGM = 0`, `DS SFX = 100%`), in-game **`F1 -> Audio` Visual Track Mapper** (any filename -> any stage), **Global Jukebox / Playlist mode** (mute all 30 DS BGMs + Shuffle/Prev/Next), and double-clickable Windows Explorer wizard (`mods/music/Configurar_Musica.bat`).
  - **2D Widescreen (Verified Presentation):** `WidescreenTheatre` (`342×192` 16:9 canvas with 4:3 gameplay + docked 4:3 Map/Status sidebar), `SmartCrop16x9` (`OVERSCAN` 1:1 + `-24..+24 px` offset + exact touch mapping), and `Balanced16x10`.

### Done (`v1.2.0` — Multi-Pass Modern 2D Upscalers, HD-2D Bloom, Expanded Display Suite & Seamless True 2D Widescreen)
- **PR #29 (`v1.1.2` Security & Packaging Hardening):** Native MSVC 2022 `CastlevaniaDawnOfSorrow.exe` (`443 KB`, 5 OS DLLs only), explicit 4-file `runtime/` packaging allowlist, pinned `dsd.exe` SHA-256, portable `-march=x86-64 -mtune=generic` preset.
- **Sharp Bilinear + Bandlimited Pixel GPU Shaders (DXIL `ps_6_0` + SPIR-V Vulkan 1.1):** Automatic per-axis integer prescale + `fwidth` subpixel edge (`sharp-bilinear`) and C2 quintic Hermite anti-shimmer filter (`bandlimited-pixel`, `filter_mode = 5u`) for distortion-free crispness on any aspect ratio (`16:9`, `16:10`, `21:9`, non-integer windows).
- **Opt-in True 2D Widescreen `16:9` (`342×192`, Experimental):** Live-togglable in `F1 -> Screen & Layout` and `recomplauncher.json` (`dos_true_widescreen`, default `false`). Expands *Dawn of Sorrow (USA ACVE)*'s 3D-ortho BG0 + hardware 2D BG2 (`64×32` 512px tilemap) + camera centering/clamping to true `342×192` in multi-screen rooms (`g_state[0x08] == 0x02`, `width_screens >= 2`), with automatic `256×192` pillarbox on titles, prologues, pause/equip menus, and single-screen rooms, plus `wrap_x` sky-backdrop fix (`PR #32`).
- **Expanded Display & Graphics Suite (`ADR-016`):** Multi-monitor selector, `2x..6x` windowed scale presets, `21:9 Ultrawide Cinema`, `0..10%` Display Safe Zone / Overscan margin, Widescreen HUD alignment (`Edge-Anchored` vs `Centered 4:3`), 3-mode VSync (`Off`/`On`/`Adaptive`), live `120 Hz` Frame Interpolation toggle, `3D MSAA` (`Off/2x/4x/8x`), 4 one-click Visual Profiles, and 80-byte GPU post-process shader (DXIL `ps_6_0` + Vulkan 1.1 SPIR-V) adding Gamma, Color Temperature, Highlight Bloom, Display Mask Intensity, and CRT Curvature.
- **Seamless True 2D Widescreen & Curated Linear-Light Upscalers (`ADR-017`):** Fixed `1×N` HW 2D `BG2` parallax backdrop cutoff at `x = 256` (`gpu2d.cpp` modulo-256 wrap) and `x = 271` 3D atmospheric fog quad seam (`native_3d_raster.cpp` / `GPU3D.cpp`, verified `delta = (0,0,0)` on Lost Village Bridge & Plaza); replaced blurry `xBR 2x` + `Sharpen: Subtle` defaults with linear-sRGB `Pixellate` (default), `Pixel-AA`, and upgraded `Bandlimited Pixel`, moiré-free analytical `Scanlines`/`CRT`/`LCD`, center-aligned `Sharpen` (`Off` default), and a decluttered `F1 -> HD Graphics` menu.
- **Modern 2D Upscalers & Multi-Pass HD-2D Pipeline (`ADR-018`):** Multi-pass SDL3 GPU pipeline (`DosGpuShaderState::render_multipass`, DXIL `ps_6_0` + SPIR-V `-Os` compact ubershader) adding **MMPX 2×** (NVIDIA), **OmniScale**, **ScaleFX-Hybrid 3×**, **Selective Anti-Dither (GDAPT)**, **5-Pass Dual Kawase HD-2D Bloom** with CRT-aligned additive composite, and **HD-2D Remaster** / **Vector HD (ScaleFX)** one-click Visual Profiles (`<= 0.8 ms` GPU time).

### Done (Post-`v1.2.0` — Generic Local Mod Support & Creator-Respect Cleanup)
- **PR #35 (`@Xarishark`):** RecompLauncher save backup paths for `{data}/saves/definitive` & `{data}/saves/profiles`, Windows-only `system` manifest, and direct game-page badge link.
- **Generic Local Mod Support (Issues #43, #44, #30):** Removed all bundled/listed third-party mods and translations (`mods/ptbr/`, `mods/definitive/`, `mods/catalog.json`, `tools/fetch_community_mods.py`, third-party entries in `mods/registry.json`), added native C++ `.xdelta`/`.vcdiff`/`.ips` decoders in `dos_rom_patch.cpp` + auto-discovery in `{data}/mods/profiles/` with isolated saves, added offline `tools/import_local_mod.py`, switched default baseline to `Original USA`, and hardened release packaging against `.dospatch`/`.xdelta`/`.ips`/`.bps` leakage.
- **Exact `60.0 Hz` Vertical Sync (`sync60`, Issue #39):** Added `DosVsyncMode::Sync60Hz` with exact `60.000 Hz` frame pacing and pitch-preserving WSOLA Hann micro-splicing in `DosPitchPreservingAudioSync` (stutter-free on 60 Hz LCDs with zero crackle and zero pitch shift).
- **In-Game Patch Importer, Quick Per-Mod Patch Buttons, PT-BR v1.1 Slots & Minimap HUD (Samus Returns 16:9):** Added inline **`Patch...`** and **`Official Page`** buttons next to every non-builtin mod slot in `F1 -> Mods & Campaigns`, clean-room `manual_import` compatibility slots (zero files bundled) with full credits & outreach tracker (`docs/CREDITS.md`, `docs/CREATOR_OUTREACH.md`) for **Tradução PT-BR v1.1 (Vanilla & DE)** (`leomontenegro6/cdos-traducao-ptbr`, João13 Traduções), **Definitive Edition+**, **Eternity of Sorrow** (`@Wet-Band-Aid`, Issue #44), **Alucard's Requiem**, and **Dracula's Curse**, generic **`Import Patch...`** + **`Open Mods Folder`**, and `NdsScreenLayout::MinimapHud` (`minimap-hud`, compact `24%` top-right map overlay + **1-Click 16:9 Metroidvania HUD** preset).

### Done (Post-`v1.2.1` — Fatia 1: DJW/LZMA `xdelta3`, GBA Slot-2 Bonus & Mod Preview Panel)
- **Issue #50 (`runtime/xdelta3.exe`):** Packaged Xdelta 3.1.0 (Apache-2.0) alongside `nds_runner.exe` (`tools/build.py`, `tools/package_recomplauncher.py`, `tools/rbs_artifact.py`) so DJW/FGK/LZMA-compressed `.xdelta` patches (*Definitive Edition+ v2.3*, *Tradução PT-BR v1.1*) load natively out of the box.
- **Issue #51 (GBA Slot-2 *Aria of Sorrow* Bonus):** Clean-room 192-byte GBA header (`A2CE`) toggleable in `F1 -> Mods` & `recomplauncher.json` unlocking the **Rare Ring** and **Mina's Doll**.
- **Issue #44 (`@Wet-Band-Aid`) & `@leomontenegro6` Feedback:** Added **Mod Info & Preview Card** inside `F1 -> Mods` before installation, authorized PT-BR v1.1 status (`leomontenegro6/cdos-traducao-ptbr#1`), modular `manual_import` slots (**Dawn of Dignity** `#3356`, **No Magic Seals** `#3408`, **Fixed Luck** `#3407`, **Voice Restore Project** `#10040`), and Discord community link (`https://discord.gg/s7CWbpZJ`).

### Done (Post-`v1.2.2` — Fatia 2: Modular Stackable Patch Composition & Homepage Refresh)
- **Modular Stackable Add-Ons (inspired by `cdos-patcher-tool` & `@leomontenegro6`):** Separated `mods/registry.json` into stackable `"addons"` (**Tradução PT-BR v1.1**, **Dawn of Dignity**, **No Magic Seals**, **Fixed Luck**, **Voice Restore Project**) and exclusive `"campaigns"`. Added checkboxes in `F1 -> Mods & Campaigns`, 3-way byte-diff overlay merger against clean USA `base_rom` + NDS header CRC-16/MODBUS recomputation (`0x15E..0x15F`), persistent `dos_active_addons` INI key, isolated saves per stack (`modular-stack`), and full C++/Python parity.
- **Project Homepage (`README.md`) Refresh:** Reorganized EN and PT-BR sections with a scannable feature overview and up-to-date Feature Status tables.

### Done (`v1.3.1` — Widescreen Stabilization & Minimap UX: PR #77, Issues #62, #64, #68, #69, #72)
- **True 2D Widescreen `342×192` Stabilization (`#64`, `#69`, `#72`):** Added `nds_gpu2d_set_adaptive_dos_mode` in `gpu2d.{h,cpp}` to classify Engine A OAM properly (edge/centered top-left HUD `OAM[0..29]`, contiguous centered dialogue/soul panels `OAM[30..63]` without `+86` tearing, and 342px camera-space world/damage/drop `OAM[64..127]` without `+86` shift or premature negative wrap), kept `BG1`/`BG3` contiguous, protected `342×192` aspect ratio against distortion/overscan in `frontend.cpp` & `dos_imgui_menu.cpp`, added camera-locked 1-screen arena fallback (`kDosCamMinXAddr`/`kDosCamMaxXAddr`), and patched `ov000` horizontal culling limits (`0x021A7C9C`, `0x021A94A0`, `0x021AA604`). Verified preflight on Original USA and in-memory PT-BR v1.1 (`cdos_prbr_1.1.xdelta`).
- **Menu Top-Screen Auto-Hide (`#62`):** Added persisted `dos_auto_hide_top_in_menus` (`F1 -> Screen & Layout` & `recomplauncher.json`) suppressing the PiP/Minimap top-screen inset while `g_state[0x08] == 0x0A` (Pause/Equip/Menus).
- **Zoomed Follow-Player Minimap (`#68`):** Added `dos_minimap_zoom` (`1x..4x`, `nds_minimap_crop_rect` + `nds_title_patches_dos_minimap_focus` reading `0x020C5991 == 3` & Engine B `B_OAM[40]` with blink cache) and GPU/CPU source crop support in `DosGpuShaderState::render_multipass()` / `frontend.cpp`, automatically reverting to uncropped view in Status mode.

### Done (`v1.4.0` — Save Interop `.sav`/`.dsv`, Native UI Cards & Glyphs, Cheat Manager & Mod Overlay Diagnostics: PRs #82, #83, #84; Issues `#37`, `#65`, `#67`, `#72`, `#73`)
- **Emulator Save Interop (`.sav` / `.dsv`, `#72`) & Security Remediation (`#73`):** Added 8,192-byte raw `.sav` and DeSmuME `.dsv` (8,192 + 122-byte `|-DESMUME SAVE-|` footer) import/export in `ndsrecomp` (`battery_save.{h,cpp}`, `io.{h,cpp}`, `dos_i18n`, `dos_imgui_menu`, `frontend.cpp`) with automatic pre-import backup to `{data}/backups/`, live soft reset on import, offline parity CLI [`tools/save_interop.py`](tools/save_interop.py) (`battery_save_test` + `tests/test_save_interop.py`), and `zizmor`/Dependabot alert remediation (0 open alerts on `main`).
- **Shared Native UI Cards & Graphical Controller Glyphs (`#65` Pilot):** Added reusable Dear ImGui widgets and vector `ImDrawList` button glyphs (`ndsrecomp/runner/src/dos_ui_widgets.{h,cpp}`) covering PlayStation (`X`/`O`/`[]`/`/\`, `L1`/`R1`), Xbox (`A`/`B`/`X`/`Y`, `LB`/`RB`), Nintendo (`B`/`A`/`Y`/`X`, `L`/`R`), and Keyboard keycaps (`F1`/`ESC`/`F12`), integrated into `Home`, `Screen & Layout`, `Controls` (binding table + preview strip), `Cheats`, `Mods`, and the persistent footer bar (`dos_enhancements_test` CTest).
- **F1 Cheat Manager (`#37`, `CHEAT-001..003`):** Added verified USA (`ACVE`) Main RAM cheat engine (`ndsrecomp/runner/src/dos_cheats.{h,cpp}` + `F1 -> Cheats` tab + `{data}/saves/dos-cheats.json` atomic persistence + RecompLauncher backup entry) with state-pointer/mode safety guard, 9 built-in cheats (Infinite HP/MP, Max HP/MP 999, 99 LCK, Max Combat Stats 99, Max Gold, 2x EXP, +10k Gold one-shot) with clean stat restoration, 3 quick presets, and a validated 8/16/32-bit Custom RAM Cheat Editor (`dos_cheats_test` CTest).
- **Advanced Mod & Overlay Conflict Diagnostics (`#67`, `MODS-008`):** Added pre-boot C++ NDS structure/FAT/FNT/ARM9-ARM7 overlay audit (`ndsrecomp/runner/src/dos_nds_rom_audit.{h,cpp}` + `dos_mod_registry.cpp` blocking `structurally_incompatible` merges safely), separate import/permission/tested/structural cards in `F1 -> Mods & Campaigns`, offline CLI [`tools/mod_audit.py`](tools/mod_audit.py), and [`docs/MOD_COMPATIBILITY_AUDIT.md`](docs/MOD_COMPATIBILITY_AUDIT.md) (`dos_nds_rom_audit_test` + `tests/test_mod_audit.py`).

### Exploratory community research (not committed)

- Seek collaborators and open-source tooling for independent ports of the DS trilogy (Dominus Collection context) and the GBA trilogy (Circle of the Moon, Harmony of Dissonance, Aria of Sorrow). Assess feasibility, legal provenance, shared infrastructure and existing work first. See the [community invitation](README.md#help-us-expand-the-castlevania-recompilation-ecosystem). These are not current release milestones or verified features.

### Planned (Future)

#### Security Hardening & Supply Chain Assurance (deferred)

- Create a responsible disclosure policy (`SECURITY.md`) and evaluate private vulnerability reporting.
- Triage current Code Scanning, Dependabot and secret-scanning alerts individually; fix confirmed findings, document false positives and rerun checks.
- Review branch rulesets, required PR checks, deletion/force-push protections and secret push protection before enabling them.
- Audit C/C++, Python, Gradle and pinned dependencies; evaluate OpenSSF Scorecard, Gitleaks, OSV-Scanner, Cppcheck, Clang-Tidy, Bandit and SBOM-based scanners without redundant checks.
- Verify release hashes, provenance, SBOMs, binary integrity, licensing and false-positive handling; add security evidence and regression tests to CHAD Feature Assurance.
- Extract reusable practices into Chad Recomp when validated. Existing security workflows remain in place; no settings changed in this deferred phase.

- Full start-to-credits playthrough validation for *True 2D Widescreen `342×192`* (promote from Beta to Verified — `#72`).
- Community feature requests: HD Texture Dumping/Replacement ([Issue #36](https://github.com/Neguchads/cdos-nintendods-recomp/issues/36)), Advanced Custom Music Manager ([Issue #38](https://github.com/Neguchads/cdos-nintendods-recomp/issues/38)), and European multi-language support ([Issue #40](https://github.com/Neguchads/cdos-nintendods-recomp/issues/40)). (*Cheat Manager `#37` shipped in `v1.4.0`.*)
- Native compilation on a Linux/Steam Deck runner (`#63`) and Android NDK environment (`#52`) with prebuilt SDL3 libraries.

[Back to top / Voltar ao topo](#roadmap--castlevania-dawn-of-sorrow-recompiled-acve)

---

<a id="português-br"></a>

## Português (BR)

[Inventário de funcionalidades e painel de progresso](docs/FEATURE_STATUS.md) · [Metodologia](docs/FEATURE_ASSURANCE.md). O catálogo não substitui o roadmap.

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

### Feito (`v1.1.0` na `main` — PRs #15, #17, #21, #22)
- **PR #22 (RBS & Portões de Qualidade):** Perfis incrementais de build Windows (`Build.ps1`, `tools/rbs*.py`), allowlist de ZIP + verificação SHA-256 (`tools/rbs_artifact.py`), `CHANGELOG.md`, `docs/RBS.md`.
- **PR #15 (P0/P1/P2):** Decodificador VCDIFF/IPS, composição semântica Definitive Edition + PT-BR (`dos-definitive-en.dospatch` / `dos-definitive-ptbr.dospatch`) como base padrão verificada, saves isolados e player nativo opcional de abertura (`mods/intro/opening.mp4`, nunca incluído no ZIP público).
- **PR #17 (Etapas 16A–16D — Mods & Randomizer Experimentais):** [`mods/registry.json`](mods/registry.json) declarativo, `ConflictEngine` de 3 estados (`verified` / `unverified` / `incompatible`), padding potência-de-2 para ROMs expandidas, *Eternity of Sorrow 1.2* (`unverified`, boot e ~60 FPS validados), *Albus Mode* (`unverified`, bug conhecido de movimento invertido na Issue #19), *Model ZX* / *Model Omega* (`unverified`), Mutador Nativo por Seed C++ (`unverified`, apenas stats/drops fora da progressão) e importador `dsvrandom` (`tools/import_dsvrandom.py`).
- **PR #21 (Issues #16 Música Customizada & #7 Widescreen 2D):**
  - **Música Customizada (Verificado):** Decodificadores nativos `.wav` / `.mp3` / `.ogg` (zero DLLs externas), catálogo das 30 BGMs (`00..29`), mute seletivo Nitro SDK 2.x PXI `MUTE_TRACK` (`BGM DS = 0`, `SFX DS = 100%`), **Seletor Visual por Estágio** no `F1 -> Áudio` (qualquer nome de arquivo -> qualquer estágio), **Modo Jukebox / Playlist Global** (muta todas as 30 BGMs + Aleatório/Anterior/Próxima) e assistente duplo-clique com Windows Explorer (`mods/music/Configurar_Musica.bat`).
  - **Widescreen 2D (Apresentação Verificada):** `WidescreenTheatre` (canvas 16:9 `342×192` com gameplay 4:3 + lateral acoplada de Mapa/Status), `SmartCrop16x9` (`OVERSCAN` 1:1 + offset vertical `-24..+24 px` + toque preciso) e `Balanced16x10`.

### Feito (`v1.2.0` — Escaladores 2D Modernos Multi-Passe, Bloom HD-2D, Suíte Expandida de Display & Widescreen 2D Nativo)
- **PR #29 (`v1.1.2` Endurecimento de Segurança e Empacotamento):** `CastlevaniaDawnOfSorrow.exe` nativo MSVC 2022 (`443 KB`, 5 DLLs do Windows), allowlist explícita de 4 arquivos em `runtime/`, SHA-256 travado em `dsd.exe`, preset portável `-march=x86-64 -mtune=generic`.
- **PRs #31 e #32 (Sharp Scaling & Widescreen 2D Nativo `342×192`):** Shaders GPU `Sharp Bilinear` (auto-integer) + `Bandlimited Pixel` (quíntico C2) em DXIL `ps_6_0` e SPIR-V Vulkan 1.1; modo opt-in Experimental `dos_true_widescreen` (`342×192`, 14 ganchos ARM9 com preflight, BG2 `512px`, HUD HP/MP coeso e correção de paralaxe `wrap_x`).
- **Suíte Expandida de Gráficos e Display (`ADR-016`):** Seletor multi-monitor SDL3, escala em janela `2x..6x`, `21:9 Ultrawide Cinema`, margem segura / overscan (`0..10%`), alinhamento do HUD widescreen (`Bordas 16:9` vs `Zona Segura 4:3`), VSync 3 modos (`Desligado`/`Ligado`/`Adaptativo`), Interpolação `120 Hz` ao vivo, `3D MSAA` (`Off/2x/4x/8x`), 4 Perfis Visuais de 1 clique e shader GPU de 80 bytes (Gama, Temperatura de Cor, Bloom Suave, Intensidade da Máscara e Curvatura CRT).
- **Widescreen 2D Nativo Sem Cortes & Upscalers em Luz Linear Curados (`ADR-017`):** Corrigidos o corte preto de fundos `1×N` em `BG2` de hardware em `x = 256` (wrap módulo 256 em `gpu2d.cpp`) e a emenda de névoa em `x = 271` (expansão de quads atmosféricos 3D em `native_3d_raster.cpp` / `GPU3D.cpp`, validado `delta = (0,0,0)` na Ponte e Praça da Lost Village); padrão `xBR 2x` + `Sharpen: Subtle` substituído por `Pixellate` (padrão), `Pixel-AA` e `Bandlimited Pixel` em sRGB linear, máscaras `Scanlines`/`CRT`/`LCD` analíticas sem moiré, `Sharpen` corrigido (`Off` padrão) e menu `F1 -> Gráficos HD` enxuto.
- **Escaladores 2D Modernos & Pipeline Multi-Passe HD-2D (`ADR-018`):** Pipeline multi-passe SDL3 GPU (`DosGpuShaderState::render_multipass`, ubershader compacto DXIL `ps_6_0` + SPIR-V `-Os`) adicionando **MMPX 2×** (NVIDIA), **OmniScale**, **ScaleFX-Hybrid 3×**, **Anti-Dither Seletivo (GDAPT)**, **Bloom HD-2D Dual Kawase (5 passes)** com composição aditiva alinhada à curvatura CRT, e perfis **Remaster HD-2D** / **Vetor HD (ScaleFX)** (`<= 0,8 ms` na GPU).

### Feito (Pós-`v1.2.0` — Suporte Genérico a Mods Locais & Respeito aos Criadores)
- **PR #35 (`@Xarishark`):** Backup de saves em `{data}/saves/definitive` e `{data}/saves/profiles`, manifesto `system` somente Windows e badge do RecompLauncher apontando direto para a página do jogo.
- **Suporte Genérico a Mods Locais (Issues #43, #44, #30):** Removidos todos os mods/traduções de terceiros embutidos ou listados (`mods/ptbr/`, `mods/definitive/`, `mods/catalog.json`, `tools/fetch_community_mods.py`, entradas de terceiros em `mods/registry.json`), adicionados decodificadores nativos C++ `.xdelta`/`.vcdiff`/`.ips` em `dos_rom_patch.cpp` + auto-descoberta em `{data}/mods/profiles/` com saves isolados, adicionado importador offline `tools/import_local_mod.py`, alterado padrão para `Original USA` e travado empacotamento contra `.dospatch`/`.xdelta`/`.ips`/`.bps`.
- **VSync Exato `60,0 Hz` (`sync60`, Issue #39):** Adicionado `DosVsyncMode::Sync60Hz` com pacing exato `60,000 Hz` e micro-splicer WSOLA de janela Hann em `DosPitchPreservingAudioSync` (sem engasgos em monitores 60 Hz, zero crackle e zero alteração de tom).
- **Botões Rápidos de Patch no `F1 -> Mods`, Slots PT-BR v1.1 & Minimap HUD (Samus Returns 16:9):** Adicionados botões rápidos **`Aplicar Patch...`** e **`Site Oficial`** em cada slot de mod no `F1 -> Mods & Campanhas`, slots `manual_import` clean-room (zero arquivos embutidos) com créditos completos e controle de permissões (`docs/CREDITS.md`, `docs/CREATOR_OUTREACH.md`) para **Tradução PT-BR v1.1 (Vanilla & DE)** (`leomontenegro6/cdos-traducao-ptbr`, João13 Traduções), **Definitive Edition+**, **Eternity of Sorrow** (`@Wet-Band-Aid`, Issue #44), **Alucard's Requiem** e **Dracula's Curse**, além de **`Importar Patch...`** genérico + **`Abrir Pasta de Mods`** e o layout `NdsScreenLayout::MinimapHud` (`minimap-hud` + preset **1 Clique: HUD Metroidvania 16:9**).

### Feito (Pós-`v1.2.1` — Fatia 1: `xdelta3` DJW/LZMA, Bônus Slot-2 GBA & Painel de Prévia de Mods)
- **Issue #50 (`runtime/xdelta3.exe`):** Empacotamento do Xdelta 3.1.0 (Apache-2.0) junto ao `nds_runner.exe` (`tools/build.py`, `tools/package_recomplauncher.py`, `tools/rbs_artifact.py`) para decodificar `.xdelta` com compressor secundário DJW/FGK/LZMA (*Definitive Edition+ v2.3*, *Tradução PT-BR v1.1*) sem configuração manual.
- **Issue #51 (Bônus Slot-2 GBA *Aria of Sorrow*):** Cabeçalho GBA clean-room de 192 bytes (`A2CE`) alternável em `F1 -> Mods` e `recomplauncher.json`, liberando **Rare Ring** e **Mina's Doll**.
- **Issue #44 (`@Wet-Band-Aid`) & Sugestões `@leomontenegro6`:** Painel de **Detalhes e Prévia do Mod** dentro do `F1 -> Mods` antes da instalação, PT-BR v1.1 marcado como autorizado (`leomontenegro6/cdos-traducao-ptbr#1`), slots modulares `manual_import` (**Dawn of Dignity** `#3356`, **No Magic Seals** `#3408`, **Fixed Luck** `#3407`, **Voice Restore Project** `#10040`) e link do Discord (`https://discord.gg/s7CWbpZJ`).

### Feito (Pós-`v1.2.2` — Fatia 2: Composição Modular Empilhável de Patches & Refresh da Homepage)
- **Add-Ons Modulares Combináveis (inspirado no `cdos-patcher-tool` & `@leomontenegro6`):** `mods/registry.json` separado em `"addons"` empilháveis (**Tradução PT-BR v1.1**, **Dawn of Dignity**, **No Magic Seals**, **Fixed Luck**, **Voice Restore Project**) e `"campaigns"` exclusivas. Adicionados checkboxes em `F1 -> Mods & Campanhas`, merger 3-way byte-diff em memória sobre a `base_rom` USA limpa + recálculo do CRC-16/MODBUS do cabeçalho NDS (`0x15E..0x15F`), chave INI `dos_active_addons`, saves isolados por combinação (`modular-stack`) e paridade C++/Python.
- **Refresh da Homepage (`README.md`):** Seções EN e PT-BR reorganizadas com resumo visual de destaques e tabelas de status atualizadas.

### Feito (`v1.3.1` — Estabilização Widescreen & UX do Minimapa: PR #77, Issues #62, #64, #68, #69, #72)
- **Estabilização do Widescreen 2D Nativo `342×192` (`#64`, `#69`, `#72`):** Adicionado `nds_gpu2d_set_adaptive_dos_mode` em `gpu2d.{h,cpp}` para classificar os OAMs do Engine A (HUD superior esquerdo `OAM[0..29]`, diálogos/placas contíguos `OAM[30..63]` sem rasgo de `+86`, e sprites/números de dano de combate `OAM[64..127]` no espaço 342px sem deslocamento nem wrap negativo), `BG1`/`BG3` mantidos contíguos, proteção contra esticamento/overscan do `342×192` em `frontend.cpp` & `dos_imgui_menu.cpp`, fallback automático para arenas travadas em 1 tela (`cam_min_x`/`cam_max_x`) e patches de culling horizontal em `ov000` (`0x021A7C9C`, `0x021A94A0`, `0x021AA604`). Preflight validado na ROM USA e no PT-BR v1.1 em memória (`cdos_prbr_1.1.xdelta`).
- **Auto-Ocultar Tela Superior nos Menus (`#62`):** Adicionada opção persistida `dos_auto_hide_top_in_menus` (`F1 -> Tela & Layout` & `recomplauncher.json`) para esconder o inset PiP/Minimapa quando `g_state[0x08] == 0x0A` (Pause/Equip/Menus).
- **Minimapa com Zoom Seguindo o Jogador (`#68`):** Adicionado `dos_minimap_zoom` (`1x..4x`, `nds_minimap_crop_rect` + `nds_title_patches_dos_minimap_focus` via `0x020C5991 == 3` e `B_OAM[40]` com cache anti-pisca) e recorte no pipeline GPU/CPU (`DosGpuShaderState::render_multipass()` / `frontend.cpp`), voltando à visão completa automaticamente na tela de Status.

### Feito (`v1.4.0` — Interop `.sav`/`.dsv`, UI em Cards & Glifos, Cheat Manager & Diagnóstico de Overlays: PRs #82, #83, #84; Issues `#37`, `#65`, `#67`, `#72`, `#73`)
- **Importar/Exportar Saves (`.sav` / `.dsv`, `#72`) & Auditoria de Segurança (`#73`):** Importação/exportação EEPROM 8.192 B (`.sav` e `.dsv` do DeSmuME) em `F1 -> Início` com backup em `{data}/backups/`, soft reset ao vivo, CLI [`tools/save_interop.py`](tools/save_interop.py) (`battery_save_test` + `tests/test_save_interop.py`) e correção de todos os 5 alertas `zizmor`/Dependabot (`0` abertos na `main`).
- **UI em Cards & Glifos Gráficos de Controle (Piloto `#65`):** Componentes Dear ImGui reutilizáveis e glifos vetoriais (`ndsrecomp/runner/src/dos_ui_widgets.{h,cpp}`) para PlayStation, Xbox, Nintendo e Teclado em `Início`, `Tela & Layout`, `Controles`, `Cheats`, `Mods` e no rodapé dinâmico (`dos_enhancements_test`).
- **Gerenciador de Cheats no `F1` (`#37`, `CHEAT-001..003`):** Motor em RAM Principal USA (`ACVE`) em `dos_cheats.{h,cpp}` + aba `Cheats` + JSON atômico em `{data}/saves/dos-cheats.json`, 9 cheats verificados com restauração limpa ao desligar, 3 perfis rápidos e editor customizado 8/16/32-bit (`dos_cheats_test`).
- **Detector Avançado de Conflitos de Mods e Overlays (`#67`, `MODS-008`):** Auditoria estrutural pré-boot de cabeçalho NDS, CRC-16, FNT/FAT e overlays ARM9/ARM7 em `dos_nds_rom_audit.{h,cpp}` + bloqueio seguro em `dos_mod_registry.cpp`, cards no `F1 -> Mods & Campanhas`, CLI offline [`tools/mod_audit.py`](tools/mod_audit.py) e [`docs/MOD_COMPATIBILITY_AUDIT.md`](docs/MOD_COMPATIBILITY_AUDIT.md) (`dos_nds_rom_audit_test` + `tests/test_mod_audit.py`).

### Pesquisa comunitária exploratória (sem compromisso de entrega)

- Buscar colaboradores e ferramentas open source para ports independentes da trilogia DS (contexto Dominus Collection) e da trilogia GBA (Circle of the Moon, Harmony of Dissonance, Aria of Sorrow). Avaliar viabilidade, procedência legal, infraestrutura compartilhada e trabalhos existentes. Consulte o [convite à comunidade](README.pt-BR.md#ajude-nos-a-expandir-o-ecossistema-de-recompilação-de-castlevania). Não são metas de release atuais nem funcionalidades verificadas.

### Planejado (Futuro)

#### Segurança e integridade da cadeia de fornecimento (adiado)

- Criar política de divulgação responsável (`SECURITY.md`) e avaliar relatos privados de vulnerabilidades.
- Revisar individualmente alertas de Code Scanning, Dependabot e Secret Scanning; corrigir problemas confirmados, documentar falsos positivos e reexecutar verificações.
- Avaliar rulesets, checks obrigatórios de PR, proteção contra exclusão/force push e push protection antes de ativar.
- Auditar dependências C/C++, Python, Gradle e versões fixadas; avaliar OpenSSF Scorecard, Gitleaks, OSV-Scanner, Cppcheck, Clang-Tidy, Bandit e scanners de SBOM sem redundância.
- Verificar hashes, proveniência, SBOM, integridade dos binários, licenciamento e falsos positivos; integrar evidências e regressões ao CHAD Feature Assurance.
- Reutilizar práticas no Chad Recomp após validação. Os workflows existentes permanecem ativos; nenhuma configuração de segurança é alterada nesta fase adiada.

- Validação completa de campanha (do início aos créditos) para promover *Widescreen 2D Nativo `342×192`* de Beta para Verificado (`#72`).
- Pedidos da comunidade: Dump/Substituição de Texturas HD ([Issue #36](https://github.com/Neguchads/cdos-nintendods-recomp/issues/36)), Gerenciador Avançado de Música ([Issue #38](https://github.com/Neguchads/cdos-nintendods-recomp/issues/38)) e suporte multi-idioma Europeu ([Issue #40](https://github.com/Neguchads/cdos-nintendods-recomp/issues/40)). (*Gerenciador de Cheats `#37` entregue na `v1.4.0`.*)
- Compilação nativa em runner Linux/Steam Deck (`#63`) e Android NDK (`#52`) em máquina ou workflow com bibliotecas SDL3 pré-compiladas.

### Pendências Consolidadas (Pós-`v1.4.0`)
- **A. QA manual Windows / Hardware / Campanha:** `#72` (investigar spawn inicial de Skeletons/Peeping Eyes na Lost Village + campanha completa USA/PT-BR), `#73` (instalação/update/saves no app externo RecompLauncher), `#81` (controle físico Xbox/PS/Nintendo), `#80` (confirmação visual ao vivo em DX12/Vulkan), `#65` (inspeção interativa das 8 abas `F1` em `480x320` e `640x480`) e `#67` (matriz real de mods combinados).
- **B. Médio prazo & Qualidade:** `#38` (Música), `#36` (Texturas HD), `#40` (Idiomas EU), `#70` (CI/Qualidade), `#43` (aguardando resposta do autor `@OerstedLAL`) e monitoramento do teto de `2 MiB` em `patches/ndsrecomp-local.patch` (`1,97 MB`).
- **C. Ports:** `#63` (Linux/Steam Deck) e `#52` (Android ARM64).
- **D. Limpeza local opcional (só com confirmação explícita):** `logs/`, `performance-20261201-*.jsonl`, 2 JSONs temporários em `..\Roms\`, 14+ branches antigas já mergeadas e worktree `D:/IA/Projects/cdos-playtest-docs` (preservando os `.wma` em `mods/music/`).

[Voltar ao topo / Back to top](#roadmap--castlevania-dawn-of-sorrow-recompiled-acve)


## Shared native UI design system / Sistema visual nativo compartilhado

- [x] [#65 — Windows-first native cards, settings controls and adaptive navigation (C++/ImGui migration)](https://github.com/Neguchads/cdos-nintendods-recomp/issues/65): all 8 `F1` tabs migrated onto shared cards + vector controller glyphs + responsive wrapping; live `480x320` / `640x480` visual check and multi-backend QA still open (see [design system](docs/UI_DESIGN_SYSTEM.md)).
- [ ] Reuse shared UI in separate [Android #52](https://github.com/Neguchads/cdos-nintendods-recomp/issues/52) and [Linux #63](https://github.com/Neguchads/cdos-nintendods-recomp/issues/63) ports after platform-specific validation. / Reutilizar componentes após validação de cada plataforma.


## Branch governance adoption

- [x] Prepare repository-specific v1.0 policy and inventory.
- [x] Set the requested permanent source branch set to `main`, `development` and `tests`; document candidate and release promotion flow.
- [ ] Create and verify `tests` after the open integration PRs and required gates are resolved.
- [ ] Review exact candidate CI; verify existing protections and safe legacy cleanup with the owner.


- [x] Vendor the read-only CHAD governance validator and contract tests.
- [ ] Verify exact new-head CI and independent review.
