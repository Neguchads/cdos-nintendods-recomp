# v1.4.0 distribution audit (#73)

Date: 2026-12-02. **Archive integrity verified; Windows installation pending.**

## Verified evidence

- Published asset: [CastlevaniaDawnOfSorrowRecomp-v1.4.0-Windows-x64.zip](https://github.com/Neguchads/cdos-nintendods-recomp/releases/tag/v1.4.0), 76,174,571 bytes.
- SHA-256 recomputed from downloaded bytes: `7e236f6c703be6ab79eb6659e796508a03fee802f84cdcd6eeb695420524764d`.
- Published checksum sidecar matches both filename and digest.
- Original validator at `f2e8f8a7d7531af1f17e0155ff5e68ac129dfbe2` passed: allowed archive paths, no duplicate/symlink/traversal or unexpected entries, size limits, CRC integrity, complete SHA256SUMS coverage and payload hashes, MZ headers, manifest identity and launcher path dependencies.
- Packaged `recomplauncher.json` equals the manifest JSON from the exact release-tag commit.
- [GitHub Actions verification job](https://github.com/Neguchads/cdos-nintendods-recomp/actions/runs/46857260587/job/143376937376) succeeded, including the step executing the audit. Workflow source is preserved at [audit commit 0638c2b](https://github.com/Neguchads/cdos-nintendods-recomp/blob/0638c2b7ece7a393de74b3f55fe0c561d970bd47/.github/workflows/verify-v1-4-0-once.yml). The one-time workflow is removed from the merge candidate to avoid recurring downloads.

## Scope and remaining gates

No binaries were executed, modified or uploaded. The verification runner used no game ROM, BIOS, secrets or third-party scanning services. Integrity and structure checks do not prove build provenance, license clearance, absence of malware, or Windows runtime correctness. The release and main are unchanged.

Before closing #73: on a clean Windows environment with a legally obtained USA ROM, import the exact release ZIP into RecompLauncher, start the runner, verify input identity and configuration, test restart, save isolation and update/rollback. Record launcher version, build SHA, OS, renderer, steps, outcomes and sanitized logs. Do not attach ROMs, private saves or unauthorized assets.
