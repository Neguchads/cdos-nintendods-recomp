# Changelog

## [1.4.2](https://github.com/Neguchads/cdos-nintendods-recomp/compare/v1.4.1...v1.4.2) (2026-12-02)


### Bug Fixes

* **release:** ship and validate dependency license notices ([#96](https://github.com/Neguchads/cdos-nintendods-recomp/issues/96)) ([d771d43](https://github.com/Neguchads/cdos-nintendods-recomp/commit/d771d43f4dfeab401b91ad5b697795b2cbbe363f))

## 1.4.1 (2026-12-02)

### Fixed & Improved (PRs #87, #88, #89, #91, #92 — Issues #65, #73, #80, #81)
- **Prologue Story Text Crawl 342×192 Widescreen Fix (#80):** added `nds_gpu2d_adaptive_wide_bg_eligible` in `gpu2d_window.h` + `gpu2d.cpp` so foreground overlay BGs with `(bgcnt & 3u) < prio3d` (`bgcnt[2] = 0x4E08 < prio3d = 1` inside `WIN0`) stay centered in native `256×192` composition without text clipping or right-margin VRAM artifacts, verified by `gpu2d_window_test` and live headless `342×192` captures (`DISPLAY-004` remains `beta` pending full Lost Village initial spawn audit & campaign playtest).
- **Opt-In Controller Screen-Swap Shortcut (`Swap screens (F3)`, #81):** added `dos_map_switch_button` (`Off` / `Back` / `L3` / `R3`) under `F1 -> Controls`, invoking `swap_live_main_screen()` (`!runtime_menu_open()`, primary controller, conflict & hold guarded, keeping guest `SELECT` untouched when already assigned).
- **Complete 8-Tab Responsive UI Card Migration (#65):** migrated all remaining 20 legacy `begin_section` blocks across **HD Graphics**, **Audio**, **Controls**, **Mods & Campaigns**, and **Performance & Dev** in `dos_imgui_menu.cpp` onto `dos_ui_begin_card` / `dos_ui_end_card` (`29` balanced cards across all `8` tabs, `0` legacy `begin_section` calls) with `same_line_if_fits`, dynamic text-width `same_line_if_button_fits`, and `responsive_w`.
- **Release Integrity Audit, ROM-Free C++ CI & Docs Sync (#73):** added `tools/test_native_source.sh` on GitHub Actions CI, published `docs/qa/V1_4_0_DISTRIBUTION_AUDIT.md`, synchronized the homepage status SVG baseline (`quality/features.json` + `assets/dashboard/*.svg`), and updated `README` (`8` tabs), `ROADMAP.md`, `HANDOFF.md`, and `NOTAS.md`.

## 1.4.0 (2026-12-01)

### Added & Improved (PRs #82, #83, #84 — Issues #37, #65, #67, #72, #73)
- **Emulator Save Interoperability (`.sav` / DeSmuME `.dsv`, #72):** added native 8,192-byte raw `.sav` and `.dsv` (`|-DESMUME SAVE-|` 122-byte footer) import/export in `F1 -> Home` (`battery_save.{h,cpp}`, `io.{h,cpp}`, `frontend.cpp`) with automatic pre-import backup in `{data}/backups/`, live soft reset on import, and offline CLI [`tools/save_interop.py`](tools/save_interop.py).
- **F1 Cheat Manager (#37):** added an offline-verified USA (`ACVE`) Main RAM cheat engine (`dos_cheats.{h,cpp}`, new **`Cheats`** tab in `F1`, atomic persistence at `{data}/saves/dos-cheats.json` registered in `recomplauncher.json`), featuring gameplay/pause state guards, 9 built-in cheats (Infinite HP/MP, Max HP/MP 999, Max Luck 99, Max Combat Stats 99, Max Gold, 2x EXP, +10k Gold one-shot) with clean stat restoration when disabled, 3 quick presets, and a validated 8/16/32-bit Custom RAM Cheat Editor.
- **Native UI Cards & Vector Controller Glyphs (Pilot for #65):** added reusable responsive card/badge widgets and crisp `ImDrawList` vector glyphs (`PlayStation`, `Xbox`, `Nintendo`, `Keyboard`) in `dos_ui_widgets.{h,cpp}`, piloted across `Home`, `Screen & Layout`, `Controls`, `Cheats`, `Mods`, and the dynamic footer bar.
- **Advanced Mod & Overlay Conflict Diagnostics (#67):** added pre-boot C++ Nintendo DS header CRC-16, ARM9/ARM7/FNT/FAT, and 32-byte overlay-table inspection (`dos_nds_rom_audit.{h,cpp}` + streaming verification inside `dos_mod_build_rom_from_registry()`), blocking `structurally_incompatible` combinations cleanly before boot without modifying ROMs or isolated saves; surfaced Import Support / Creator Permission / Tested Status / live Structural Diagnostics cards in `F1 -> Mods & Campaigns`, plus offline CLI [`tools/mod_audit.py`](tools/mod_audit.py) and [`docs/MOD_COMPATIBILITY_AUDIT.md`](docs/MOD_COMPATIBILITY_AUDIT.md).
- **Security & QA Remediation (#73):** resolved all 5 workflow/Dependabot `zizmor` alerts (`persist-credentials: false`, `cooldown: default-days: 7`) with 0 open alerts on `main`.

## 1.3.1 (2026-12-01)

### Fixed & Added (PR #77 — Issues #62, #64, #68, #69, #72)
- **True 2D Widescreen `342×192` Stabilization (`#64`, `#69`, `#72`):**
  - Implemented `nds_gpu2d_set_adaptive_dos_mode` (`gpu2d.{h,cpp}` + `title_patches.cpp`) to classify Engine A sprites cleanly: anchored/centered top-left HUD (`OAM[0..29]`), contiguous centered dialogue/soul panels (`OAM[30..63]`, removing the `+86 px` mid-screen split), world-space combat/damage/drop sprites (`OAM[64..127]`) placed natively in `0..341` camera space with signed 9-bit `>= 384` wrap handling, and contiguous `BG1`/`BG3`.
  - Protected `342×192` aspect ratio against distortion/overscan in `frontend.cpp` (`set_render_logical_size`, `compute_effective_placement`) and automatically switched incompatible aspect modes to `Letterbox` when enabling True 2D Widescreen (`dos_imgui_menu.cpp`), verified on both clean USA and PT-BR v1.1 (`--ptbr-patch`).
  - Added dynamic `ensure_sample_target` resizing in `frontend.cpp` for `256 <-> 342` runtime transitions when `dos_antialiasing > 0` or `supersampling > 1`.
  - Added camera-locked 1-screen room/boss arena detection (`0x020F7094` vs `0x020F7098`, cleanly restoring `wrap_x = 0`), independent-preflight `ov000` culling patches (`0x021A7C9C`, `0x021A94A0`, `0x021AA604`), and Lost Village bridge water fill + cyan surface wave expansion (`0x021BECA8`, `0x021BEDAC`, plus `>= 4 px` untextured quad threshold in `GPU3D.cpp` and `native_3d_raster.cpp`).
- **Auto-Hide Top Screen in Menus (`#62`):** added persisted `dos_auto_hide_top_in_menus` (`F1 -> Screen & Layout` & `recomplauncher.json`) using `nds_title_patches_dos_in_game_menu()` (`g_state[0x08] == 0x0A`) to hide the PiP/Minimap top-screen inset while Pause/Equip menus are open without changing layout settings or touch geometry.
- **Bloodstained-Style Zoomed Follow-Player Minimap (`#68`):** added persisted `dos_minimap_zoom` (`1x..4x`), cropping inside the 8 px Castle Map border around Soma's `B_OAM[40]` blinking dot (`0x020C5991 == 3`, `+16` double-size affine 16x16 center, 8-bit vertical negative wrap, blink-off decoy guard), scaled dynamically via `SDL_GetTextureSize` (`dos_antialiasing > 0`), reverting to the full uncropped view on Status (`SELECT`), and enabling `3x` zoom automatically when selecting `MinimapHud` or clicking **1-Click 16:9 Metroidvania HUD**.

### Changed & Tooling (PRs #74, #75, #76)
- **CI & Dependencies:** updated GitHub Actions dependencies (`codeql-action`, `anchore/sbom-action`, `zizmor-action`, `actions/upload-artifact v7.0.2`, `googleapis/release-please-action v5.0.0`).

## 1.3.0 (2026-11-26)

### Added
- **Modular Stackable Patch Composition in Memory (Fatia 2, inspired by `cdos-patcher-tool` & `@leomontenegro6`):** split `mods/registry.json` into **Modular Add-Ons (`"addons"`)** (**Tradução PT-BR v1.1**, **Dawn of Dignity**, **No Magic Seals**, **Fixed Luck**, **Voice Restore Project**) and exclusive **Campaigns (`"campaigns"`)**. Players can now combine any subset of installed modular add-ons via checkboxes in `F1 -> Mods & Campaigns`, using a **3-way byte-diff overlay merger against the clean USA `base_rom`** + automatic NDS header CRC-16/MODBUS (`0x15E..0x15F`) recomputation, persistent `dos_active_addons` INI key, isolated saves per stack (`modular-stack`), and full Python/C++ parity (`tools/mod_resolver.py`, `dos_mod_registry.cpp`).
- **Homepage (`README.md`) Refresh:** updated both English and Portuguese (BR) sections with a concise *Key Features at a Glance* overview and refreshed Feature Status tables covering Modular Stackable Mods, Authorized PT-BR v1.1, bundled `xdelta3.exe`, GBA Slot-2 *Aria of Sorrow* Bonus, Exact `60.0 Hz` Pitch-Preserving VSync, Minimap HUD 16:9, and the community Discord.

## 1.2.2 (2026-11-26)

### Fixed & Added
- **Bundled `runtime/xdelta3.exe` (Apache-2.0, Issue #50):** `tools/build.py`, `tools/package_recomplauncher.py`, and `tools/rbs_artifact.py` now stage and verify `runtime/xdelta3.exe` (Xdelta 3.1.0, Apache-2.0) alongside `nds_runner.exe`, fixing `.xdelta` patches using DJW/FGK/LZMA secondary compressors (e.g., *Definitive Edition+ v2.3* and *Tradução PT-BR v1.1*) out of the box.
- **GBA Slot-2 Bonus: *Aria of Sorrow* (`dos_gba_slot2_aria`, Issue #51):** added a clean-room 192-byte GBA cartridge identification header (`CASTLEVANIA2` / `A2CE`) toggleable in `F1 -> Mods & Campaigns` and `recomplauncher.json` to unlock the **Rare Ring** at game start and **Mina's Doll** in Hammer's shop without needing a GBA ROM.
- **Mod Info & Preview Card in `F1 -> Mods` (Issue #44) & Modular Mod Links:** added an inline **`Info`** (`Detalhes`) button and bordered preview panel displaying mod description, version, author credits, and official link before installation, plus `manual_import: true` slots for **Dawn of Dignity** (`#3356`), **No Magic Seals** (`#3408`), **Fixed Luck** (`#3407`), and **Voice Restore Project** (`#10040`), updated **Tradução PT-BR v1.1** status to **Authorized** (`leomontenegro6/cdos-traducao-ptbr#1`), and added the community Discord link (`https://discord.gg/s7CWbpZJ`).

## 1.2.1 (2026-11-26)

### Added
- **Per-Mod Quick `Patch...` & `Official Page` Buttons in `F1 -> Mods`, PT-BR v1.1 Slots & Full Creator Credits:** added targeted 1-click **`Patch...`** (`Aplicar Patch...`) and **`Official Page`** (`Site Oficial`) buttons next to every non-builtin mod slot in `F1 -> Mods & Campaigns`, plus clean-room `manual_import: true` compatibility slots (zero files bundled or downloaded) for **Tradução PT-BR v1.1 (Vanilla & Definitive Edition)** (full credits to **Hyllian, Solid One/`@leomontenegro6`, Neko Belmont, Mysterioso, denim, djmatheusito, victoriemini**, official GitHub release & **João13 Traduções**), **Definitive Edition+**, **Eternity of Sorrow** (`@Wet-Band-Aid`, authorized #44), **Alucard's Requiem (SOTN & CV3)**, and **Dracula's Curse (Trevor Mode)**, alongside [`docs/CREATOR_OUTREACH.md`](docs/CREATOR_OUTREACH.md).
- **In-Game Patch Importer (`F1 -> Mods & Campaigns`) & Authorized Eternity of Sorrow Slot:** added **`Import Patch (.xdelta / .ips / .dospatch)...`** (native SDL3 file picker validating VCDIFF/IPS/DOSPATCH magic bytes and atomically installing into `{data}/mods/profiles/` with immediate rescan & toast feedback) and **`Open Mods Folder`** buttons directly inside `F1 -> Mods`, plus an optional `manual_import: true` compatibility slot for **Eternity of Sorrow** with explicit author permission and full credit to **`@Wet-Band-Aid`** ([Issue #44](https://github.com/Neguchads/cdos-nintendods-recomp/issues/44), zero mod files bundled or downloaded).
- **Minimap HUD (Samus Returns 16:9) Layout & 1-Click 16:9 Metroidvania HUD Preset:** added `NdsScreenLayout::MinimapHud` (`minimap-hud`, compact translucent `24%` top-right map inset with `4 px` margin and `16..50%` PiP sizing) and a **1-Click 16:9 Metroidvania HUD** preset in `F1 -> Screen & Layout` (combining True 2D Widescreen `342×192`, `Minimap HUD`, `80%` opacity, and `Edge-Anchored` HUD), also exposed in `recomplauncher.json` and `F2` layout cycling.
- **Native `.xdelta` / `.vcdiff` & `.ips` Patch Loading in `nds_runner.exe`:** built-in RFC 3284 VCDIFF (with automatic `xdelta3.exe` fallback for DJW/FGK/LZMA secondary compressors) and IPS decoders in `dos_rom_patch.cpp`, plus automatic discovery of `.dospatch`, `.xdelta`, `.vcdiff`, `.xdelta3`, and `.ips` files dropped directly into `{data}/mods/profiles/` with isolated saves (`saves/profiles/<id>-v1.0-<hash8>/dos.sav`). Players can load any mod obtained directly from its creator without Python conversion.
- **Exact `60.0 Hz` Vertical Sync with Pitch-Preserving Audio (`sync60`, Issue #39):** added `DosVsyncMode::Sync60Hz` (`F1 -> HD Graphics -> VSync Mode -> 60Hz Exact Sync (Pitch-Preserving)` & `recomplauncher.json`), pairing VSync + exact `60.000 Hz` frame pacing with a real-time WSOLA (Waveform Similarity Overlap-Add) Hann-windowed micro-splicer so the DS's `59.8261 Hz` clock syncs stutter-free to 60 Hz LCDs without audio crackles or pitch shift.

### Changed & Removed (Creator Respect & Generic Mod Support — Issues #43, #44)
- **Removed all bundled and listed third-party mods/translations:** removed `mods/ptbr/dos-ptbr.dospatch`, `mods/definitive/dos-definitive-{en,ptbr}.dospatch`, `mods/catalog.json`, `mods/reports/definitive-*.json`, `tools/fetch_community_mods.py`, and all third-party community entries from `mods/registry.json` (`Albus Mode`, `Model ZX`, `Model Omega`, `Eternity of Sorrow`, `Alucard's Requiem`, `Dracula's Curse`, `Definitive Edition+`).
- **Generic local mod support (`F1 -> Mods & Campaigns`):** `ndsrecomp` (`dos_mod_registry.cpp`) and `tools/mod_resolver.py` now automatically discover any user-supplied `*.dospatch` placed in `{data}/mods/profiles/` with isolated saves (`saves/profiles/<id>-v<ver>-<hash8>/dos.sav`), paired with the offline local patch importer [`tools/import_local_mod.py`](tools/import_local_mod.py) (`.xdelta`/`.ips`/`.dospatch`/`.zip`, zero hardcoded URLs or network downloads).
- **Clean-room baseline default & packaging gates:** switched default content baseline to `Original USA (Retail ACVE)`, moved optional user-supplied patch arguments in `recomplauncher.json` to `{data}/mods/...`, and hardened `tools/package_recomplauncher.py` and `tools/rbs_artifact.py` to reject `.dospatch`/`.xdelta`/`.ips`/`.bps` files in release archives.
- **RecompLauncher save backups & Windows-only manifest (PR #35 by `@Xarishark`):** added `{data}/saves/definitive` and `{data}/saves/profiles` to `recomplauncher.json` `saves`, removed unshipped `system.linux`, and linked the README badge directly to `recomplauncher.com/game/cdos-nintendods-recomp`.

## 1.2.0 (2026-11-25)

### Added
- **Multi-Pass Modern 2D Upscalers & HD-2D Pipeline (ADRs 016–018 — Direct3D 12 DXIL `ps_6_0` `56,272 B` + Vulkan 1.1 SPIR-V `-Os` `91,884 B`):**
  - **8 curated 2D pixel-art & modern scalers (`<= 0.8 ms` GPU time):** IEC 61966-2-1 linear-sRGB **`Pixellate`** (exact 1.0 px analytical area box — new default), **`Pixel-AA`** (1.5 px cubic smoothstep), **`Bandlimited Pixel`** (TheMaister cosine-lobe integral), **`MMPX 2×`** (Morgan McGuire & Mara Gagiu / NVIDIA 2021 detail-preserving 2× offscreen pass), **`OmniScale`** (Lior Halphon / *SameBoy* smooth perceptual edge scaler), **`ScaleFX-Hybrid 3×`** (3× vector-curve & subtle interior reverse-AA pass), plus `Nearest` and `Bilinear` (legacy `xbr2x`/`scale2x`/`sharp-bilinear` INI keys remain backward-compatible).
  - **Selective Anti-Dither (`GDAPT`, `dos_anti_dither`):** optional pre-pass blending true 1px checkerboard and vertical-stripe dithering in linear light while leaving outlines and text untouched.
  - **5-Pass Dual Kawase HD-2D Bloom:** `1/2 -> 1/4 -> 1/8 -> 1/4 -> 1/2` bilinear pyramid + additive composite (`SDL_BLENDMODE_ADD`) aligned to CRT curvature, bezel, and vignette.
  - **Expanded Display & Graphics Suite (`F1` + `recomplauncher.json`, `49` INI defaults):** live **Monitor Selector** (multi-monitor SDL3 detection), **Windowed Scale Presets** (`Auto`, `2x..6x`), **21:9 Ultrawide Cinema**, **Display Safe Zone / Overscan Margin** (`0..10%`, preserving exact touch mapping), **Widescreen HUD Alignment** (`Edge-Anchored 16:9` vs `Centered 4:3 Safe Zone`), **3-Mode VSync** (`Off`, `On`, `Adaptive`), live **120 Hz Frame Interpolation**, persistent **3D MSAA** (`Off / 2x / 4x / 8x`), live **Gamma** (`70..150%`), **Color Temperature** (`-30..+30`), **Display Mask Intensity** (`0..100%`), **CRT Screen Curvature & Bezel** (`0..30%`), and **6 One-Click Visual Profiles** (*Modern HD Crisp*, *HD-2D Remaster (Bloom)*, *Vector HD (ScaleFX)*, *Pixel Purist*, *Classic CRT*, *DS Handheld*).
- **Opt-in True 2D Widescreen `16:9` (`342×192`, Beta, ADR-015 & ADR-017):**
  - Live-togglable in **`F1 -> Screen & Layout`** and `recomplauncher.json` (`dos_true_widescreen`, default `false`).
  - Expands *Castlevania: Dawn of Sorrow (USA ACVE)*'s hybrid 3D-ortho BG0 + hardware 2D BG2 (`64×32` 512 px tilemap) + camera centering/clamping (`0x020F7098`) to true `342×192` (`16:9`, zero sprite stretching) in multi-screen rooms (`g_state[0x08] == 0x02` and `width_screens >= 2`), keeping the HP/MP HUD unsplit (`center_width = 8`) and automatically letterboxing to native `256×192` on title screens, prologues, pause/equip menus, and single-screen/Save rooms.

### Fixed & Improved
- **Seamless True 2D Widescreen Backdrops & Mist (ADR-017):**
  - Fixed `1×N` (`256 px`) hardware 2D `BG2` parallax sky/castle backdrops cutting off to black at `x = 256` (e.g., Lost Village Bridge `0x022DD9F8` and Plaza `0x022DFCF8`) via `nds_gpu2d_set_adaptive_wide_bg_wrap_mask` modulo-256 wrapping in `gpu2d.cpp` and `wrap_x` on `1×N` 3D backdrops in `title_patches.cpp`.
  - Fixed the `x = 271` vertical mist/atmosphere brightness seam by expanding untextured axis-aligned fullscreen 3D atmospheric quads (`0..255..276 px`) to full `RenderWidth` (`342 px`) in `native_3d_raster.cpp` and melonDS `GPU3D.cpp` without mutating shared vertices (`delta(271-270) = (0, 0, 0)`).
- **Sharper Post-Processing & Decluttered `F1 -> HD Graphics` Menu (ADR-017):**
  - Replaced noisy default `xBR 2x` + `Sharpen: Subtle` with `Pixellate` + `Sharpen: Off` across `game.toml`, `recomplauncher.json`, and runtime defaults, while keeping legacy `xBR 2x`/`Scale2x` visible in the combo preview if loaded from an older `dos-settings.ini`.
  - Fixed the mid-texel split bug in GPU `Sharpen` (now samples true `±1` texel centers), upgraded `Scanlines`, `CRT Aperture`, and `NDS LCD Grid` to moiré-free analytical cosine waves aligned to texel boundaries and locked to native 192 DS lines across 2×/3× offscreen scalers, collapsed *Advanced Image Calibration*, gated *CRT Curvature* on active CRT mode, and kept PiP inset crisp (`Pixellate`).

## 1.1.2 (2026-11-24)

### Security & Release Hardening
- **Native MSVC 2022 launcher (`CastlevaniaDawnOfSorrow.exe`):** `tools/build.py` now compiles the standalone Windows launcher with Microsoft Visual Studio 2022 (`cl.exe /std:c++20 /O2 /MT` + `rc.exe`, `443 KB` vs `1.35 MB` MinGW `-static`, importing only core Windows OS DLLs) with `LLVM-MinGW` kept as fallback, eliminating the `llvm-mingw -static` PE heuristic signature (`BitDefender Gen:Variant.Lazy.751345`).
- **Explicit `runtime/` packaging allowlist:** replaced `shutil.copytree("runtime", ...)` in `tools/package_recomplauncher.py` with an explicit 4-file allowlist (`nds_runner.exe`, `SDL3.dll`, `libc++.dll`, `libunwind.dll`) so stray files in `runtime/` can never leak into a release ZIP.
- **Toolchain & preset integrity:** pinned required SHA-256 (`5917df26...`) for `dsd.exe` in `tools/setup_toolchains.py` and switched `CMakePresets.json` Windows preset from `-march=native` to portable `-march=x86-64 -mtune=generic`.

## 1.1.1 (2026-11-24)

### Fixed
- **Portable x86-64 Windows release binaries:** switched `tools/build.py` release flags from `-march=native` to portable `-march=x86-64 -mtune=generic` so `nds_runner.exe` and `CastlevaniaDawnOfSorrow.exe` run on any x64 CPU without illegal-instruction crashes (`SIGILL`).
- **Native Windows UTF-8 paths & AV manifest hardening:** embedded [`launcher/app.manifest`](launcher/app.manifest) (`requestedExecutionLevel level="asInvoker"`, Windows 10/11 `supportedOS`, `PerMonitorV2` DPI, and `<activeCodePage>UTF-8</activeCodePage>`) into both `CastlevaniaDawnOfSorrow.exe` and `runtime/nds_runner.exe`, added UTF-8 path fallback in `runner/src/main.cpp`, and stripped unused sections (`-ffunction-sections -fdata-sections -Wl,--gc-sections -fno-ident`) from `CastlevaniaDawnOfSorrow.exe` (`2.16 MB -> 1.35 MB`) to eliminate common AV false-positive heuristics (`BitDefender Gen:Variant.Lazy`).
- **Clearer ROM boot diagnostics:** `main.cpp` now logs the exact path, byte size, and expected USA dump details (`67,108,864` bytes, `ACVE`, CRC32 `135737f6`, SHA-1 `47530ff87e608f88105a314fdf36dc385f8dec94`) when a ROM is missing, truncated, or modified.

## 1.1.0 (2026-11-24)

### Stable / Verified
- **Definitive Edition (EN & PT-BR) built in:** semantic in-memory deltas (`dos-definitive-en.dospatch`, `dos-definitive-ptbr.dospatch`) integrating *Dawn of Dignity* portraits, *Fixed Luck*, *No Required Touch Screen*, Gergoth/Death/Abaddon 100% souls fix, Black Panther behind Throne Room, and Alucard Sword as the default baseline, with **Original USA** kept as an advanced compatibility mode in `F1 -> Mods & Campaigns`.
- **Custom Music Engine (`.wav` / `.mp3` / `.ogg`, Issue #16):** native zero-DLL decoders (built-in RIFF/WAVE + `dr_mp3.h` + `stb_vorbis.c`), automatic detection of all 30 *Dawn of Sorrow* BGM tracks (`00..29`), selective Nitro SDK 2.x PXI `MUTE_TRACK` silencing (DS BGM `0` while preserving 100% of DS SFX and `STRM` voices), in-game **`F1 -> Audio` Visual Track Mapper** (assign any audio filename to any of the 30 stages), **Global Jukebox / Playlist mode** (mute all 30 DS BGMs and play selected songs continuously with Shuffle/Prev/Next), and double-clickable Windows Explorer wizard (`mods/music/Configurar_Musica.bat`).
- **2D Widescreen Display Modes (Issue #7):** **Widescreen Theatre** (`342x192` exact 16:9 canvas with distortion-free 4:3 gameplay + docked 4:3 Map/Status sidebar), **16:9 Smart Crop** (`OVERSCAN` 1:1 square pixels + `-24..+24 px` vertical crop offset + exact touch mapping), and **16:10 Balanced**.
- **Native Opening Video Player:** optional Windows Media Foundation + SDL3 player for locally supplied `mods/intro/opening.mp4` (not bundled in clean-room releases).
- **Mod Architecture & Build Pipeline:** declarative `mods/registry.json`, 3-state `ConflictEngine` (`verified` / `unverified` / `incompatible`), isolated saves/savestates per `profile + version + modset_hash`, power-of-two cartridge padding for expanded ROMs, RecompLauncher `{data}` save-path guards, incremental RBS build/artifact verification (`Build.ps1`, `tools/rbs*.py`), and CI security/supply-chain workflows.

### Experimental / Unverified
- **Eternity of Sorrow 1.2 (Campaign):** boots and runs at ~60 FPS (`0` dispatch misses) with isolated saves; marked `unverified` pending a full playthrough from start to credits.
- **Albus Mode (Julius Mode Pack):** marked `unverified`; known inverted movement bug tracked in [Issue #19](https://github.com/Neguchads/cdos-nintendods-recomp/issues/19).
- **Model ZX / Model Omega (Julius Mode Packs):** marked `unverified`; boot-tested with isolated saves, full playthrough pending.
- **Native C++ Seed Mutator (Offline Randomizer):** mutates non-progression regular enemy stats/drops deterministically with isolated saves and spoiler log; full progression-checked item/boss randomization remains via the local **DSVania Randomizer (`dsvrandom`)** importer (`tools/import_dsvrandom.py`).
- **Widescreen Modes:** 2D presentation modes (Theatre / Smart Crop / 16:10); true ARM9 2D camera/tilemap wide-viewport decompilation remains future work (ADR-014).

## 1.0.1 (2026-11-23)

- Fix RecompLauncher startup paths, standalone launcher and mouse bindings. See [release notes](https://github.com/Neguchads/cdos-nintendods-recomp/releases/tag/v1.0.1).

## 1.0.0 (2026-11-22)

- Initial public Windows release.
