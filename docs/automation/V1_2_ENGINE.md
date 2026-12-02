# CDOS Automata v1.2 — deterministic engine

Status: candidate until exact-head and post-merge checks pass. This extends v1.1; the persisted wire protocol remains `version: 1`, `policy: "1.1"` to preserve older journal entries. An optional `engine: {version: "1.2", queue, evidence, dead_letter, last_observation}` is initialized only under a reserved maintenance lease after merge. No destructive migration or separate scheduler.

## Controls

| Control | Python implementation |
| --- | --- |
| State Machine | reserve, transition (reserved -> running -> verifying), finish and retry; done requires verification |
| Dependency Graph | plan rejects cycles, unknown and duplicate dependencies; only completed dependencies unblock |
| Priority Engine | priority 0–3, due time, stable key; available budget at most three; blocked tasks excluded |
| Evidence Registry | finish stores verified receipt, head/base, URL, result and journal; no overwriting completed keys |
| Drift Detection | compare observed main/development/release/asset digest and size; synchronize only under state-sync reservation |
| Policy as Code | gate enforces target, exact refs, required check identities and conclusions, review, license/security, rollback, Windows build and human QA where applicable |
| Health Monitor | circuit, expired lease, in-flight task, dead letters, timestamps, remaining budget |
| Dead Letter Queue | critical or second failed attempt opens circuit, persists receipt; no automatic replay |

## Operation

Use the reviewed `tools/automation_engine.py` with standard Python only. CLI accepts a JSON object of named arguments and emits JSON, never performs network or filesystem mutations besides reading its input. Example: `python tools/automation_engine.py health input.json` where input has `state` and `now` (UTC ISO timestamp). Commands: initialize, plan, gate, health, drift, reserve, transition, retry, finish, synchronize. The eight module cadences and cooperative CAS protocol remain in the master plan and operational protocol.

The caller obtains live GitHub data, constructs exact task/evidence inputs, verifies real reviews and check-runs, runs the engine and persists returned state via expected-SHA CAS on the isolated state ref. Acquire/release remain the verified v1.1 lease protocol. Re-evaluate policy and live refs immediately before each external write; a successful local gate is not authorization by itself. GitHub rules and stricter human gates always prevail. Do not create fabricated check or human evidence. The engine cannot verify truth of supplied evidence, execute GitHub APIs, enforce external client cooperation, or substitute for an independent reviewer. If execution environment is unavailable, do not claim that the engine ran; remain read-only for gated mutations. No automatic recovery of ambiguous effects or dead-letter tasks.

## Verification

Existing CI discovers `tests/test_automation_engine.py` using the Python suite, alongside v1.1 state tests, manifest and native C++ tests. Synthetic tests cover migration/idempotency, priority/dependencies and cycles, exact checks and scope, physical QA, lifecycle and receipts, retry/dead letter, drift and health. Do not confuse synthetic evidence with actual Windows/gameplay tests. A scheduled live lifecycle is still a separate acceptance item. No administrative changes, release publication or game expansion.
