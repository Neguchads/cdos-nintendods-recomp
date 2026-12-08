# Chad Branch Governance v1.0 — CDOS NDS

Two permanent branches: main (reviewed public promotion) and development (integration). Target zero to three active human topics, with up to seven total active human/permanent refs only by documented exception. Use short English lowercase kebab-case names: fix/saves, fix/widescreen, docs/home, ci/checks. No new feature scope during consolidation. Review inactive topics weekly (seven days). Existing PR heads are grandfathered; no renaming mid-review.

Preserve automation/cdos-state (CAS leases, evidence and recovery metadata), release-please--branches--main, Dependabot and approved recovery refs outside the human topic budget. Do not merge operational state into source. PR #102 targets development and #101 targets main; keep their exact heads and request owner review of routing for #101 rather than retargeting or merging automatically.

Both permanent refs reported protected at this checkpoint. Preserve existing rules, Quality Gates, independent review where required, owner-only gameplay, save compatibility and public release approval. No direct pushes, force pushes or permanent deletion. Agents cannot delete refs or change protections. Owner checks exact head, all open/stacked PR dependencies, ancestry plus semantic equivalence and provenance before retiring a topic; preserve recovery evidence. Never reduce review requirements to satisfy the budget.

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


## Read-only policy validation

Vendored from CHAD reference commit `06bcd5f3694ee05420798760f80ec03824482c86`. Run `python tools/branch_governance.py .github/branch-governance.json`; optional `--inventory` accepts a JSON list of unique branch names. Existing CI runs the seven contract tests. Reports are advisory and cannot authorize deletion, establish equivalence, or change settings. Keep local policy exceptions and existing stronger gates. Update the vendored revision only through reviewed PRs.
