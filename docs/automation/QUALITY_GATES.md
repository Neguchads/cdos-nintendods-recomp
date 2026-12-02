# Quality gates

Every promotion targets development only. Record the exact candidate head, latest base, reviewed diff, all required checks and review status before merging with an expected-head guard. Preserve existing history (merge commit; no force-push or destructive reset). Verify post-merge tree and branch checks; stop further promotions on failures.

| Gate | Required evidence |
| --- | --- |
| Scope | Bounded approved task, no expansion or unrelated changes; no unauthorized patch/assets |
| Source | Pinned upstream, full patch apply, relevant C++ and Python tests, manifest/media validation, repository hygiene |
| Security | CodeQL, zizmor, existing supply-chain and quality checks applicable to candidate; explicit license/provenance review; no unexplained findings or weakened controls |
| CI | All applicable workflows succeeded on current head/merge candidate; skipped only where existing policy explicitly permits and not a required test; do not treat stale green as current |
| Review | No unresolved blocking threads or requested changes; honor required independent reviews. Maintainer-authorized bounded solo review may cover docs/test-only changes if no stricter rule applies; record it as assisted, not independent |
| Runtime | For runtime changes such as #87, actual full Windows build and human physical controller/gameplay acceptance before integration. Synthetic ROM-free tests cannot substitute |
| Distribution | Exact asset SHA-256, package allowlist, payload hashes, manifest and actual Windows clean install where applicable; human approval for publication/main |
| Rollback | Identify prior known-good commit and narrow revert strategy; do not restore unauthorized legacy content |

#80/#72 require human reproduction/campaign evidence; never promote Beta or close on synthetic tests alone. #73 stays open until launcher acceptance. #81 stays open until accepted physical controls. No release automation may publish, modify tags, upload binaries, or advance main without separate explicit approval.

## v1.1 evidence and execution gates

Require live state lease ownership, unexpired lease, closed circuit, reserved slot (used <= 3), unique task key, and current target base/head before mutations. Require successful exact-head checks and applicable merge candidate evidence; missing results are not green. Human QA evidence must identify reviewer, exact tested SHA or artifact digest, environment, date, test procedure and result. Existing #87 merge predates verified physical acceptance and is a documented deviation, not a waiver; do not revert automatically or promote. A stale or ambiguous write stops promotions and enters recovery. [Operational protocol](OPERATIONAL_PROTOCOL.md).
