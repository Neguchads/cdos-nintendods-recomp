# Chad Branch Governance v1.0 — CDOS NDS

Three permanent source branches: `main` for reviewed public releases, `development` for integration, and `tests` for release-candidate validation. Feature and documentation PRs target `development`; candidate changes move from `development` to `tests` through a reviewed PR after CI passes; a tested candidate moves from `tests` to `main` through a reviewed promotion PR. After publishing, sync the released `main` state back into `development` through the existing integration flow. Do not publish from a topic branch.

Only `main`, `development` and `tests` are permanent source branches. PR head branches are temporary: keep them while their PR is open, and retire them only after merge or closure, confirming no unique commit remains. Use short English lowercase kebab-case names: fix/saves, fix/widescreen, docs/home, ci/checks. Review inactive topics weekly (seven days). Existing PR heads are grandfathered; no renaming mid-review.

Preserve `automation/cdos-state` (CAS leases, evidence and recovery metadata), `release-please--branches--main`, Dependabot and approved recovery refs as infrastructure refs while their workflows require them; they are not permanent source branches. Do not merge operational state into source. PRs #101 and #102 target `development`; #103 updates this branch policy and also targets `development`. PR #101 was retargeted from `main` after the policy review; its gameplay-band defect, review and check gates remain open. Keep exact PR heads until their review gates pass.

`main` and `development` were reported protected at the earlier checkpoint. Protection for `tests` has not been verified; do not claim it is protected until checked. Preserve existing rules, Quality Gates, independent review where required, owner-only gameplay, save compatibility and public release approval. No direct pushes or force pushes. Agents cannot change protections. Before retiring a topic, verify exact head, all open/stacked PR dependencies, ancestry, semantic equivalence and provenance; preserve recovery evidence. Never reduce review requirements to satisfy the branch budget.

Machine-readable policy: .github/branch-governance.json (advisory). Administrative verification is separate; no change to permissions or Automata scheduling.

## Recovery inventory — 2026-12-07

Development baseline 835b47691271e4245f7cc8284913066aeb25a475. All existing refs retained.

| Ref | Exact tip | Protection |
| --- | --- | --- |
| `automation/cdos-state` | `e52d954f52e8c175fd8edb0b8615bdad229bec83` | not reported protected |
| `development` | `835b47691271e4245f7cc8284913066aeb25a475` | reported protected |
| `fix/auto-hide-bottom-screen-and-widescreen` | `fc008a88815570e58212efcffd1e6500f1133d6c` | not reported protected |
| `fix/save-compatibility-guardian` | `83d4a5ef9367832f6fa8afc1497fdcf38d3cb10b` | not reported protected |
| `main` | `d771d43f4dfeab401b91ad5b697795b2cbbe363f` | reported protected |
| `release-please--branches--main` | `13f9a299f55e814ba426cf9b385c70e416f0a5a8` | not reported protected |
| `test/v1.0.2-pr15` | `5633f2f898ce8314e89c4e7b180ecdd716b5cac1` | not reported protected |

## Three-branch target — 2026-12-20

The requested permanent source set is `main`, `development`, `tests`. At this inventory, `tests` does not yet exist. Open PR heads and required infrastructure refs remain temporarily present; do not claim the GitHub branch list contains only three total refs until those topics are integrated and retired and any infrastructure-ref migration is completed. PR #101 is now based on `development` to follow the integration flow; its retarget did not resolve the documented gameplay regression.


## Read-only policy validation

Vendored from CHAD reference commit `06bcd5f3694ee05420798760f80ec03824482c86`. Run `python tools/branch_governance.py .github/branch-governance.json`; optional `--inventory` accepts a JSON list of unique branch names. Existing CI runs the seven contract tests. Reports are advisory and cannot authorize deletion, establish equivalence, or change settings. Keep local policy exceptions and existing stronger gates. Update the vendored revision only through reviewed PRs.
