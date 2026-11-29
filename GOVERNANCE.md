# Repository governance (proposed for clean development)

**Status:** proposal staged on legacy development, not yet active on main. See [baseline audit](docs/DEVELOPMENT_BASELINE_AUDIT.md), #72 and #73.

## Roles and workflow

The maintainer owns release approval, provenance decisions and branch policy. Contributors may submit focused proposals, code, docs or reproducible QA. Reviewers evaluate scope, correctness, security, licensing, test evidence and regression risk; no roles are assigned automatically.

- Use main as release reference. Once the clean baseline is separately authorized, use development as integration branch and focused topic branches for changes.
- Never merge legacy development as-is; preserve branch history and approved creator-respect cleanup. No direct runtime changes or release from legacy development.
- Link issues and stable feature IDs. Search existing trackers before creating new work. Keep PRs small, explain trade-offs, record actual test outcomes and known limits.
- Propose branch protection for main and reconciled development: required relevant CI, resolved reviews, no force pushes/deletion, reviewed PRs, and narrowly documented maintainer exceptions. Administrative activation requires separate permission and verification.
- Keep Dependabot and pinned actions; review dependency/license changes, not just automated pass results.

## Review gates

| Gate | Required evidence |
| --- | --- |
| Intake | Existing issue search, scope, acceptance criteria, reproducible baseline |
| Design | Architecture and compatibility impact; ADR when significant; alternatives |
| Provenance | Exact source revisions, licenses/notices, permissions; no unauthorized ROM, BIOS, patches, assets, saves, binaries or secrets |
| Implementation | Focused diff, test cases, failure handling, backwards compatibility |
| Verification | Actual build/test commands and results; manual gameplay evidence where relevant; platform limits |
| Release | Manifest/package validation, save safety, approved license review, explicit maintainer authorization |

Use [main Feature Assurance](https://github.com/Neguchads/cdos-nintendods-recomp/blob/33a699174d9aa401fcb66dafb0cd7aea5ad19d2b/docs/FEATURE_ASSURANCE.md) as canonical status policy. No verification status promotion merely because an issue closes or CI succeeds. Keep runtime evidence separate from documentary claims.

## Templates and documentation

Draft English templates are included in this branch. Existing main public bug/feature forms must be preserved on adoption. The default branch controls public GitHub issue templates; drafts here are not active public forms. Add review process and branch policy only on the authorized clean baseline. Use HANDOFF.md, ROADMAP.md and the canonical registry; never manually duplicate progress percentages. Native UI remains C++/Dear ImGui (#65).

## CI adoption plan

Main currently has CI, feature-status, CodeQL, supply-chain, advanced-quality, catalog and security workflows, but CI and feature-status push/PR branch filters target main only. Legacy development lacks feature-status and advanced-quality. Do not enable release workflows on development or activate legacy CI merely to make status green. On the clean baseline, extend non-release CI and feature-status gates to development, review each workflow's permissions/triggers, run manifest, clean-room, patch lint and deterministic portal checks, and require review of relevant check results. Release automation remains main-only unless explicitly approved.
