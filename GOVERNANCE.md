# Governance

## Maintainer authorization — 2026-12-02

The maintainer explicitly authorized CDOS Autonomous Maintainer v1.0 for `Neguchads/cdos-nintendods-recomp`: adaptive mode, hourly schedule, at most three bounded tasks per run, all eight modules enabled. Consolidation only; no feature expansion.

The sole integration target is `development`; use scoped topic branches and PRs, preserve history, and never force-push. The policy is a record of delegated authority, not a substitute for GitHub permissions or branch protection. It does not override stricter existing rules.

The agent may read, triage, fix bounded defects and CI, run existing tests, prepare PRs, and integrate validated changes into development under the gates in [Quality Gates](docs/automation/QUALITY_GATES.md). Maintainer-assisted review is not independent third-party review. Record the actual reviewer and evidence. Do not approve one's own work as independent or bypass required reviews.

Human approval remains mandatory for gameplay acceptance, main promotion, releases, deleting branches, changing security/permission policies, uncertain licensing, destructive operations, and scope expansion. Do not close issues requiring gameplay on source-only evidence. Do not restore or distribute unauthorized ROMs, BIOS, mods, patches, private saves or media. No external upload or paid service without separate authorization.

The user may pause or revoke the agent at any time in ChatGPT's scheduled tasks. If authorization, connector access, policy or evidence is uncertain, stop mutations and report the blocker. No unattended host access or credentials are implied.

## v1.1 authorization — 2026-12-02

The maintainer authorized the upgrade of the existing scheduled task, not a new task: same eight modules, hourly adaptive mode, maximum three tasks, development-only integration. Use isolated operational state ref `automation/cdos-state` for metadata only, cooperative CAS lease, task budget, idempotency, circuit breaker, recovery and evidence protocol. No administrative permission changes authorized. [Branch protection proposal](docs/automation/BRANCH_PROTECTION_PROPOSAL.md) is pending explicit approval; no rules were applied. Preserve current main and all concurrent history.

## v1.2 authorization — 2026-12-02

The maintainer authorized the ordered consolidation of #90, observed v1.4.1 state sync, verified v1.1 lifecycle, then an upgrade of the same scheduled task. Add deterministic state machine, dependency/priority planning, evidence registry, drift detection, policy gates, health and dead-letter handling only. Same eight modules, hourly schedule, adaptive mode, maximum three bounded tasks, development-only integration. No additional automation, administrative rule changes, main/release writes or game feature expansion. Retain all existing human and security gates. Enable v1.2 mutation mode only after reviewed source, passing exact candidate and post-merge CI, and compatible state initialization.


## Chad Branch Governance v1.0

Apply [branch lifecycle](docs/BRANCHES.md) without weakening the existing authorization, gates or state-ref protocol.
