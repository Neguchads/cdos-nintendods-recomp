# Post-v1.4.0 consolidation audit

Date: 2026-12-01. Scope: #73, #80, #81, #72 only; no new feature expansion.

## Baseline and release evidence

- Main / v1.4.0: `f2e8f8a7d7531af1f17e0155ff5e68ac129dfbe2`. Tree `fc59008fa60b87ef7f866777af74336446252e89` (151 entries, recursive listing not truncated; no tracked .nds/.dospatch/.xdelta/.ips/.bps/BIOS paths found).
- [Public release](https://github.com/Neguchads/cdos-nintendods-recomp/releases/tag/v1.4.0): Windows ZIP, 76,174,571 bytes, SHA-256 `7e236f6c703be6ab79eb6659e796508a03fee802f84cdcd6eeb695420524764d`, separate checksum asset. Metadata verified, not binary hash recomputation. Clean RecompLauncher install, save migration and update are unverified.
- Main workflows at this revision: [CI](https://github.com/Neguchads/cdos-nintendods-recomp/actions/runs/46770743152), [CodeQL](https://github.com/Neguchads/cdos-nintendods-recomp/actions/runs/46770743219), [Feature Status](https://github.com/Neguchads/cdos-nintendods-recomp/actions/runs/46770743222), [Advanced Quality](https://github.com/Neguchads/cdos-nintendods-recomp/actions/runs/46770743782), [Release Planning](https://github.com/Neguchads/cdos-nintendods-recomp/actions/runs/46770743250): success. PR #85 reports 7/7 C++ tests and 67 Python tests (1 skipped); not independently rerun here.

## History and conflict resolution

Development `143188533e02791cf3e3a5abec6fe700ac650bdb`, 6 exclusive commits, 60 behind main; common ancestor `90b47b40cd1a54feee7c13124c7303a2eab0822f`. Compare reports 37 legacy-changed paths. The reconciliation candidate deliberately uses the current main tree as the resolution for all conflicting runtime, build, packaging, manifest, registry, credits and documentation paths. It records both parents and adds only this audit, English roadmap/handoff entries and non-release CI adjustments. No legacy binary or patch content is copied. Existing historical objects remain reachable; this is not a history purge or a license clearance.

| Legacy commit | Disposition |
| --- | --- |
| 1b47127 | Preserve history only. Old bundled Definitive deltas/catalog/reports rejected; current local importer and intro implementation retained. |
| 673e460 | Preserve history; audit current save/profile behavior under #72 rather than transplant old runtime patch. |
| b367ba3 | Superseded launcher documentation; keep current main manifest/docs. |
| 392d4ee | Preserve prior merge history; use current main packaging guards rather than old conflict resolution. |
| 6550bc7 | Portal and engineering proposal archived in history; stale snapshot not adopted in this stabilization slice. |
| 1431885 | Governance and templates reviewed as candidates; defer adoption to focused review rather than copy obsolete policy or expand scope. |

The old mod deltas must never return to the active tree or packages. No history rewriting, force-push or direct main mutation. Review the candidate tree and merge into development after CI. Preserve old SHA for investigation; do not build or distribute old tree. Future promotion to main requires independent approval. Existing default-branch protections were reported false by the branch API; no administrative policy changed.

## Source inspection and issue gates

- #81: in baseline `patches/ndsrecomp-local.patch`, lines 21094–21103 implement F3 by toggling `options.pip_main_screen`, synchronizing display, saving settings and showing a toast. The existing runtime command `dos.swap_screens` (lines 17990, 18401, 20427) should be reused rather than emulating keyboard events. Inspect SDL gamepad capture and guest mapping before binding; do not take SELECT away from the original game. Opt-in, persisted, conflict-aware and edge-triggered; no duplicate activation while held, menu capture, disconnect/reconnect, F3 and layouts regression.
- #80: baseline patch identifies game mode 0x01 as prologue and 0x02 as live gameplay (line 24201). This is a lead, not a root-cause diagnosis. Capture v1.4.0 intro with true widescreen on/off and native viewport; isolate presentation from game-state hooks. Skeleton/Peeping Eye activation is part of #72; trace spawn/update/draw separately before changing bounds.
- #72: PR #77 tested limited Lost Village and UI scenes, not full campaign; PR #82 tested save parser but not interactive native file dialogs. Use legal local USA and authorized PT-BR profiles, DX12/Vulkan, original 256x192 vs 342x192, room boundaries, both directions, bosses, panels, drops, backgrounds, save import/export and profile isolation. Keep beta status. Log commit, build, settings, room, steps, expected/actual, test output and captures (no proprietary assets in repo). Do not broaden ARM9/overlay patches without verified addresses and preflight/restore tests.
- #73: validate actual release archive and checksum on an authorized host; RecompLauncher clean install, settings persistence, saves, update/rollback and package provenance. Do not claim compatibility merely from API metadata.

## CI and limitations

Enable existing non-release CI, feature-status and CodeQL on development PR/push, plus Advanced Quality on development pushes; retain action pins, minimal permissions and existing main-only release planning. Extend source clean-room guard to reject known ROM patch formats, case-insensitively. No new dependencies or workflows. Candidate CI and runtime tests are not yet executed in this audit; GitHub clone unavailable in this environment. No gameplay fixes or release publication. Review and record candidate results before merge.

## Reconciliation result

PR #86 merged into development at `853ff9189d705d801fa25b089e9d6538483761fc` after CI, CodeQL, zizmor, Feature Status and Advanced Quality passed. The merge tree equals the reviewed candidate tree. Post-merge CI [46786983953](https://github.com/Neguchads/cdos-nintendods-recomp/actions/runs/46786983953), CodeQL [46786983200](https://github.com/Neguchads/cdos-nintendods-recomp/actions/runs/46786983200), Feature Status [46786983046](https://github.com/Neguchads/cdos-nintendods-recomp/actions/runs/46786983046) and Advanced Quality [46786983836](https://github.com/Neguchads/cdos-nintendods-recomp/actions/runs/46786983836) succeeded. No main commits missing. Main unchanged.

## #81 candidate acceptance

Use F1 > Controls > Swap screens (F3). Default Off; Back is unavailable while assigned to guest SELECT. L3/R3 are selectable only when free. Existing guest bindings, menu capture, and touch/Prime input take precedence. Only the connected primary controller's button-down dispatch can trigger the same action as F3. Test Xbox/PlayStation/Nintendo controllers, hold/release, remap conflict, reconnect, native layouts, full map return, and INI persistence. Windows runner compilation and 8/8 DoS CTest targets passed locally; physical gamepad QA stays open on #81.

## Consolidation evidence — 2026-12-02

- [x] PR #88 merged to development at `2213cca1c0932640b3b2b8524911471e9a134482`. Five ROM-free C++ source targets passed on the pinned upstream; all PR workflows and four post-merge workflows passed. [Native test evidence](https://github.com/Neguchads/cdos-nintendods-recomp/actions/runs/46856671759/job/143374928687).
- [x] #73: independently recomputed SHA-256 of the published v1.4.0 ZIP and compared the sidecar, validated package allowlist, CRC, internal payload checksums, Windows binary headers, launcher startup paths, and exact tag manifest equality using the original release validator (`docs/qa/V1_4_0_DISTRIBUTION_AUDIT.md`, merged in PR #89 at `855334b`).
- [x] PR #87 (`#81`) merged to development at `03f49c4` after CI workflows, local Windows `nds_runner.exe` build, and 8/8 DoS CTest targets passed; physical Xbox/PlayStation/Nintendo controller QA stays open on #81.
- [x] #80 & #65 (PR #91, `1fe7d09`): fixed Prologue Story Text Crawl wide eligibility (`nds_gpu2d_adaptive_wide_bg_eligible` in `gpu2d_window.h`/`gpu2d.cpp` + `gpu2d_window_test` + headless 342x192 capture), migrated all 8 F1 tabs onto shared responsive cards (`29` balanced cards, `0` legacy `begin_section`), and synchronized `v1.4.0` dashboard/docs.
- [ ] #72: investigate Lost Village initial Skeleton/Peeping Eye spawn rules under 342px wide camera and complete start-to-credits campaign QA (`DISPLAY-004` stays `beta`).
- [ ] #73: perform clean Windows RecompLauncher installation, update/rollback and settings/save persistence checks on an authorized local ROM. No new release authorized.
