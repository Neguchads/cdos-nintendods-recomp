# Engineering vision and widescreen stabilization

Date: 2026-11-29. English. Documentation-only proposal. [Portal](project-portal.html) · [Maintenance](PROJECT_PORTAL.md) · [Roadmap](../ROADMAP.md) · [Handoff](../HANDOFF.md).

## Baseline and governance

> **Branch safety / current status (2026-11-29):** this is the legacy `development` branch. Before this documentation-only update it was 4 commits ahead and 50 behind `main` (`33a6991`). Historical sections below describe older builds, not the current public release or permission to distribute old bundled mods. Current release documentation is on [main](https://github.com/Neguchads/cdos-nintendods-recomp/tree/main). Follow #72 and #73: do not merge, reset, force-push, or open a public PR from unreviewed legacy content. Audit provenance and obtain separate authorization for clean-source adoption first. No runtime changes or test results are claimed.

- Main audit: `33a699174d9aa401fcb66dafb0cd7aea5ad19d2b`; pinned upstream ndsrecomp `e4a7f419eef6610e7e29df5aed96aa7a700cd493`.
- Use current main quality registry and issues as sources; legacy development is not a current build baseline. No unauthorized third-party assets, ROMs, BIOS, save data or patches distributed.
- No runtime changes or gameplay tests in this documentation update. Static mechanisms and hypotheses are distinguished below.

## Architecture (current and proposed)

```mermaid
flowchart TD
 A[Original ARM9 game state] --> B[14 title-specific preflight hooks]
 B --> C[GPU3D world and projection]
 B --> D[GPU2D background]
 B --> E[OAM OBJ and native UI]
 C --> F[Adaptive compositor]
 D --> F
 E --> F
 F --> G[SDL3 DX12 or Vulkan]
 H[Proposed context-aware policies] -.-> B
 H -.-> F
 I[Native F1 Dear ImGui] --> G
```

| Finding | Evidence | Required next step |
|---|---|---|
| OAM cull hook changes 256 to 344 | [Patch 20449–20483](https://github.com/Neguchads/cdos-nintendods-recomp/blob/33a699174d9aa401fcb66dafb0cd7aea5ad19d2b/patches/ndsrecomp-local.patch#L20449-L20483) | Trace actual damage/drop producer; do not assume OAM owns all gameplay sprites |
| Signed 9-bit X and positional HUD offsets | [Upstream renderer](https://github.com/RetroPortingToolKit/ndsrecomp/blob/e4a7f419eef6610e7e29df5aed96aa7a700cd493/runner/src/gpu2d.cpp#L910-L970) | Check wrapping and separate world/FX/HUD without changing legitimate negative coordinates (#69) |
| Fallback uses gameplay state and room width | [Policy](https://github.com/Neguchads/cdos-nintendods-recomp/blob/33a699174d9aa401fcb66dafb0cd7aea5ad19d2b/patches/ndsrecomp-local.patch#L20520-L20644) | Verify HUD movement, state transitions and clean preflight restoration (#69, #64) |
| No explicit lifecycle hooks in patch table | [14 sites](https://github.com/Neguchads/cdos-nintendods-recomp/blob/33a699174d9aa401fcb66dafb0cd7aea5ad19d2b/patches/ndsrecomp-local.patch#L20458-L20473) | Locate spawn/update/cull/draw independently; Manticore, doors, ice, enemies (#72) |
| HUD center band is 8px; panel fragmentation reported | [Compositor](https://github.com/Neguchads/cdos-nintendods-recomp/blob/33a699174d9aa401fcb66dafb0cd7aea5ad19d2b/patches/ndsrecomp-local.patch#L19455-L19541) | Trace BG/OBJ/window paths and dialogue state; safe contiguous panels or native fallback (#72) |
| Atmospheric quad expansion limited by geometry | [Raster](https://github.com/Neguchads/cdos-nintendods-recomp/blob/33a699174d9aa401fcb66dafb0cd7aea5ad19d2b/patches/ndsrecomp-local.patch#L20225-L20294) | Compare backgrounds across rooms, not only previously fixed Lost Village scenes (#72) |
| Raw save loader enforces exact byte count | [Upstream loader](https://github.com/RetroPortingToolKit/ndsrecomp/blob/e4a7f419eef6610e7e29df5aed96aa7a700cd493/runner/src/battery_save.cpp#L23-L59) | Validate 8192-byte EEPROM saves, conversion, backup and profile isolation (#72) |

Xamexer supplied gameplay observations and images; Solid One discussed stability, original framing and saves. No uploaded community images are republished here. Exact reporter build, modset, renderer and room IDs remain pending.

## Proposed execution sequence

### P0 — Safe development baseline
Audit the four legacy-exclusive commits and their provenance; identify approved changes, plan a clean integration from current main, preserve security and creator-respect cleanup. No merge/reset or public PR from legacy content until separately authorized.

**Gate:** Reviewed integration plan and verified clean baseline.

### P1 — Widescreen diagnostics and coordinate integrity
Trace OAM and GPU3D producers, viewport, room state, camera, hook preflight and actual object positions. Separate HUD anchoring from world coordinates.

**Gate:** Deterministic transform tests plus gameplay evidence.

### P1 — Entity lifecycle and rendering
Trace creation, update, culling and draw submission independently; preserve original gameplay timing, collisions and bosses.

**Gate:** Documented before/after captures and behavior parity.

### P1 — Context-aware original UI
Distinguish original game panels from the native F1 menu. Keep dialogue and soul panels continuous; hide nonessential secondary overlay only in appropriate contexts.

**Gate:** No fragmented panels, covered stats or lost touch input.

### P1 — Save interoperability and mod compatibility
Validate 8192-byte raw EEPROM saves, profile paths, failure handling and authorized local patch combinations. No redistribution or universal compatibility claims.

**Gate:** Safe migration and reproducible compatibility evidence.

### P2 — Campaign QA and distribution
Test full campaign, DX12/Vulkan, original/true wide and authorized profiles. Validate RecompLauncher package, manifest and clean install separately.

**Gate:** Reviewed campaign evidence; no automatic Beta promotion.

### P3 — Independent platforms and extensions
Maintain Linux and Android as separate deliverables. Other managers and localization research retain their own trackers; do not expand gameplay scope before stability.

**Gate:** Per-feature and per-platform evidence; no implied release dates.

## QA matrix

| ID | Scope | Required test |
|---|---|---|
| QA-01 | Combat coordinates | Kill two enemies on left and right; track damage and drops, verify pickup collision. |
| QA-02 | Entity visibility | Enter, exit and backtrack rooms with doors, ice, enemies and composite Manticore parts. |
| QA-03 | Context transitions | Compare wide/narrow rooms, pause, dialogue, soul acquisition, boss arenas and live toggles. |
| QA-04 | Backgrounds | Compare 2D, 3D, parallax, native raster and fallback paths where available. |
| QA-05 | Mod isolation | Compare clean ACVE and authorized local PT-BR with identical renderer/layout; log hook mismatches. |
| QA-06 | Battery saves | Validate 8192-byte raw saves, wrong size, profile destination, backup, export and reload. |
| QA-07 | Presentation | Test both HUD modes, PiP, minimap, original aspect and True 2D Widescreen; verify touch requirements. |
| QA-08 | Release and platforms | Record commit, renderer, version, room, mod hash, evidence and limits; independently validate platforms. |

Every run records release, commit, platform, backend, layout, scaling, viewport, HUD mode, room, ROM identity, mod hash/order, reproduction, expected/actual result, evidence and limitations. Use locally owned test saves; never expose private save contents or copyrighted ROM data. Test original 256×192 and 342×192, clean USA and authorized PT-BR, Direct3D 12 and Vulkan, narrow/wide rooms and transitions. Do not equate boot/CI success with gameplay validation. Registry DISPLAY-004 remains Beta, DISPLAY-005 Planned and SAVE-005 Unverified until supported changes are reviewed.

## Project-wide backlog snapshot

Open issues at capture time; live issue state is authoritative.

- [#73 — Integration audit: RecompLauncher distribution and public project intelligence](https://github.com/Neguchads/cdos-nintendods-recomp/issues/73)
- [#72 — Bug / QA: True 2D Widescreen stabilization — entity culling, dialogue composition, backgrounds and campaign validation](https://github.com/Neguchads/cdos-nintendods-recomp/issues/72)
- [#71 — Research: Cross-game localization, bestiary standardization and shared terminology tools](https://github.com/Neguchads/cdos-nintendods-recomp/issues/71)
- [#70 — Research: Castlevania community translations and Collection localization](https://github.com/Neguchads/cdos-nintendods-recomp/issues/70)
- [#69 — Widescreen HUD anchoring, damage number positioning and controller button glyphs](https://github.com/Neguchads/cdos-nintendods-recomp/issues/69)
- [#68 — Add minimap in the top-right like Bloodstained: Ritual of The Night](https://github.com/Neguchads/cdos-nintendods-recomp/issues/68)
- [#67 — Feature: Advanced Mod Compatibility, Overlay Analysis & Conflict Detection](https://github.com/Neguchads/cdos-nintendods-recomp/issues/67)
- [#65 — Feature: shared native UI design system — cards, checkboxes and adaptive navigation (Windows first)](https://github.com/Neguchads/cdos-nintendods-recomp/issues/65)
- [#64 — Bug: True 2D Widescreen 16:9 causes stretched or distorted rendering with PT-BR translation](https://github.com/Neguchads/cdos-nintendods-recomp/issues/64)
- [#63 — Linux x86_64 & ARM64 Port — Steam Deck, Anbernic, R36S and PortMaster](https://github.com/Neguchads/cdos-nintendods-recomp/issues/63)
- [#62 — Auto Hide The Top Screen in Menus](https://github.com/Neguchads/cdos-nintendods-recomp/issues/62)
- [#61 — Castlevania: Portrait of Ruin Recomp Request](https://github.com/Neguchads/cdos-nintendods-recomp/issues/61)
- [#52 — Android ARM64 Port — phones, single-screen and dual-screen handhelds](https://github.com/Neguchads/cdos-nintendods-recomp/issues/52)
- [#40 — Multi-language support](https://github.com/Neguchads/cdos-nintendods-recomp/issues/40)
- [#38 — Feature: Advanced Custom Music Manager](https://github.com/Neguchads/cdos-nintendods-recomp/issues/38)
- [#37 — Feature: Advanced Cheat Manager](https://github.com/Neguchads/cdos-nintendods-recomp/issues/37)
- [#36 — Feature: Texture Dumping and Custom Texture Replacement](https://github.com/Neguchads/cdos-nintendods-recomp/issues/36)

## Documentation and release governance

Use existing `quality/features.json` and generator from main; never manually promote feature statuses in a portal. #73 tracks distribution and NAVI aggregate data. #65 tracks native widgets and platform-specific validation; HTML documentation is not an in-game UI stack. Other platform, manager and research issues remain independent.
