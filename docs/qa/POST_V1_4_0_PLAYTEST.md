# Post-v1.4.0 regression acceptance

Scope: #80 and #72. Note: PR #88 (`2213cca`) initially added a test-only prologue fallback gate; PR #91 (`1fe7d09`) later fixed the `#80` Prologue Story Text Crawl in `gpu2d_window.h`/`gpu2d.cpp` (`nds_gpu2d_adaptive_wide_bg_eligible`, verified by `gpu2d_window_test` and headless `342x192` captures). Interactive DX12/Vulkan confirmation and `#72` (`DISPLAY-004` Beta -> Verified) remain open pending the manual matrix below.

## Source evidence
- The title patch already gates true widescreen on live gameplay, valid room bounds and opcode preflight, while PR #91 excludes foreground overlay layers with `(bgcnt & 3u) < prio3d` (`0x4E08` inside `WIN0`) from adaptive wide stretching so the prologue story text crawl renders centered in `256x192`.
- Existing synthetic coverage exercises gameplay, camera-locked arenas, prologue fallback (`title_patches_test`), and `nds_gpu2d_adaptive_wide_bg_eligible` (`gpu2d_window_test`).
- No speculative ARM9/`ov000` enemy spawn opcode hooks were added for `#72`.

## Required Windows runtime matrix
| Case | Expected | Evidence required |
| --- | --- | --- |
| #80 intro, native 256 and true widescreen 342 | Correct centered original composition, no stretched UI or clipping | Same save/ROM, capture on both modes, renderer and resolution |
| #80 intro to gameplay and pause/resume | Native fallback during scripted screens, widescreen restored only when eligible | Capture transition and diagnostics |
| #72 wide rooms, narrow rooms and locked bosses | No invalid culling, missing sprites or camera drift | DX12 and Vulkan where supported; room IDs and before/after captures |
| #72 skeletons and Peeping Eyes | Spawn/despawn behavior equivalent to original gameplay | Repeat crossing edges in both directions; distinguish original spawn rules from rendering |
| #72 campaign, menus and saves | No regression of HUD, dialogue, drops, map, boss encounters or save interoperability | Clean USA and authorized local PT-BR patch; full campaign evidence |

Set `NDS_DOS_WIDE_DIAG=1` in the launch environment to gather existing diagnostics. Do not publish ROMs, personal saves, proprietary data or unauthorized patches. Run the existing native `title_patches_test` and `gpu2d_window_test` targets and record CTest output before approval. Source and headless checks do not replace actual gameplay. `#72` remains Beta and `#80` stays open until interactively confirmed in a live DX12/Vulkan window.

PR #86 reconciliation was merged at `853ff9189d705d801fa25b089e9d6538483761fc` after 5/5 PR workflows succeeded. Post-merge CI, CodeQL, Feature Status and Advanced Quality also succeeded. PR #87 covers controller screen swapping separately. The public main and release v1.4.0 are unchanged. No release promotion is authorized by this test plan.

## Native source gate

Run `bash tools/test_native_source.sh CLEAN_NDSRECOMP_CHECKOUT` from this repository, using a clean disposable pinned upstream checkout including its pinned arm-recomp-core dependency. The CI job runs this command on Ubuntu. It applies the patch in place to that checkout, builds and executes five existing C++ tests without game input, and removes its temporary executable directory. Never point it at a working upstream tree. Windows CTest and gameplay remain independent gates.
