# CDOS Autonomous Maintainer v1.0 — Master Plan

## Configuration

- Repository: Neguchads/cdos-nintendods-recomp.
- Mode: adaptive; scheduled every 60 minutes; maximum three eligible bounded tasks per invocation (zero when none).
- Single coordinator; sequential promotions. GitHub Actions executes technical checks; the scheduled ChatGPT agent orchestrates using available connector capabilities. No promise of continuous execution, local Windows access, or unlimited runs.
- All eight modules enabled. No feature expansion; baseline public v1.4.0 remains unchanged.

| Module | Cadence | Operation |
| --- | --- | --- |
| PR Consolidation | Hourly | Re-read heads, reconcile safely, review, fix, re-run applicable checks, merge only gated PRs into development |
| Issue Intelligence | Every 6 hours | Triage, deduplicate by evidence, update scoped issues; no premature closure |
| Security & License Audit | Daily | Inspect CodeQL, zizmor, supply chain, dependency/license provenance and clean-room guard; stop on uncertainty |
| Native Regression Assurance | Every PR | Existing Python/manifest and ROM-free C++ jobs; require applicable Windows build and human gameplay evidence |
| Release Assurance | On release metadata change or open #73 work | Read-only checks of exact published asset; no publication or repeated downloads |
| Branch Governance | Daily | Inventory divergent/stale branches; preserve history; propose cleanup, never delete |
| Documentation Sync | After meaningful integration | English ROADMAP/HANDOFF and evidence; log exact SHAs and links |
| Community Progress Report | Weekly | Summarize actual integrations, open issues, test evidence, blockers and next priorities; never auto-publish external posts |

## Initial queue

| Order | Scope | Exit criterion |
| --- | --- | --- |
| 0 | #89 published archive evidence | Reconcile with latest development (including design-system contract), verify docs-only diff, current CI and review gates, then merge |
| 1 | Governance bootstrap PR | Review and integrate these policies and the English roadmap/handoff after #89; resolve docs overlap without losing evidence |
| 2 | #87 / #81 controller screen swap | Reconcile after prior merges; native source tests already passed on earlier head; full Windows runner build and human physical controller acceptance mandatory before merge |
| 3 | #73 launcher acceptance | Preserve verified ZIP evidence; clean install, update/rollback, save isolation and persistence require human Windows evidence |
| 4 | #80 intro | Reproduce on v1.4.0; use existing diagnostics and synthetic regression coverage; no speculative runtime hooks |
| 5 | #72 campaign | Validate native/wide, DX12/Vulkan, USA and authorized local PT-BR, rooms, bosses, HUD, dialogue, culling and saves; keep Beta until human evidence |

Order is adaptive: skip blocked tasks, work only on eligible independent slices, no bypass. No promotion while a required check is missing, stale, queued, failed, or unreviewed. Re-read base and head immediately before each mutation; use expected head leases. If a base moved, reconcile cleanly and revalidate; do not overwrite concurrent changes. Prefer existing PRs and workflows, no duplicate open tasks.

## Run protocol

1. Read live repository state, policies, current queue and last meaningful log entry; inspect exact PR heads/base and existing workflow results. Determine due modules from timestamps/evidence, not from a guessed clock. 
2. Select up to three eligible bounded tasks in priority order. One task is a single review/fix/reconciliation/merge or bounded audit/report; related evidence updates belong to that task. Never start overlapping promotions; wait for a subsequent invocation when checks are pending. At most one retry for a transient failure per unchanged head; investigate real failures before retrying. If connector unavailable, stop and notify.
3. Record actual operations, tests, exact SHAs, links, outstanding risks, human gates and next action in English via scoped PRs or relevant issue/PR comments. Update ROADMAP/HANDOFF after meaningful integration; use a docs PR when needed rather than direct writes. Avoid recursive documentation-only churn. Use existing execution log as index, not a mandatory heartbeat commit.
4. Report meaningful changes or new blockers. Weekly summary (once per ISO week, target Monday local time; if missed, next eligible run) in ChatGPT and/or repository evidence. Do not spam unchanged results.

## Operational limits

Treat scheduled task and connector capabilities as actual limits. No local game execution or human test certification. Respect review requirements and security/licensing gates. Do not modify other repositories, workflow permissions, secrets, release tags or main. No third-party upload. If no eligible work, enter monitor-only/no-op for that invocation. Human can pause the schedule.
