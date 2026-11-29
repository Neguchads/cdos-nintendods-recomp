# Development baseline audit — 2026-11-29

**Status:** static audit completed; integration blocked pending explicit approval. Related: #72, #73. No build, game execution, license clearance, branch reconciliation or new release.

## Revisions

- Main: `33a699174d9aa401fcb66dafb0cd7aea5ad19d2b`
- Legacy development (before this audit): `6550bc7f0d0779be0c4a23bd71e4c45d78d12027`
- Merge base: `90b47b40cd1a54feee7c13124c7303a2eab0822f`
- Divergence at audit: 5 exclusive development commits, 50 missing main commits. Future documentation commits change the count.
- [Compare](https://github.com/Neguchads/cdos-nintendods-recomp/compare/main...development)

## Exclusive commit disposition

| Commit | Scope | Decision |
| --- | --- | --- |
| [1b47127](https://github.com/Neguchads/cdos-nintendods-recomp/commit/1b471270cc49b9477d3a8908c4b7566c63b620d8) | Bundled mod importer, Definitive deltas, intro and profile changes | Do not transplant; PR #15 previously delivered these capabilities, then #45 explicitly removed bundled mods. Independently review generic code if a gap remains. |
| [673e460](https://github.com/Neguchads/cdos-nintendods-recomp/commit/673e46076a9a2a8390276fd5df243db1ceefca5a) | EEPROM cache reload, UI/content switch | Main patch still includes SRAM clear, persistence reset and profile-switch code; audit exact behavior and test, do not cherry-pick old patch wholesale. |
| [b367ba3](https://github.com/Neguchads/cdos-nintendods-recomp/commit/b367ba313090e03c22513fc9932d00465aad3540) | 32-key launcher documentation | Superseded by main's 48-setting manifest; do not restore obsolete paths or counts. |
| [392d4ee](https://github.com/Neguchads/cdos-nintendods-recomp/commit/392d4ee67c4e60b2e9b17ad4228717d871c92437) | Old merge; package_recomplauncher.py conflict | Do not reuse merge resolution automatically. |
| [6550bc7](https://github.com/Neguchads/cdos-nintendods-recomp/commit/6550bc7f0d0779be0c4a23bd71e4c45d78d12027) | Portal and audit documentation | Candidate for selective clean-source adoption, after review; do not copy legacy README/roadmap wholesale. |

## Concrete evidence

- Legacy tree contains `mods/definitive/dos-definitive-en.dospatch`, `mods/definitive/dos-definitive-ptbr.dospatch`, `mods/catalog.json` and mod reports; these are absent from the audited main tree. Do not publish or restore them. Credit does not prove permission.
- [PR #45](https://github.com/Neguchads/cdos-nintendods-recomp/pull/45) explicitly removes bundled third-party deltas and adds generic local mod support; [PR #15](https://github.com/Neguchads/cdos-nintendods-recomp/pull/15) is historical only.
- [Main packaging guard](https://github.com/Neguchads/cdos-nintendods-recomp/blob/33a699174d9aa401fcb66dafb0cd7aea5ad19d2b/tools/package_recomplauncher.py#L56-L60) forbids patch extensions; legacy [packaging script](https://github.com/Neguchads/cdos-nintendods-recomp/blob/6550bc7f0d0779be0c4a23bd71e4c45d78d12027/tools/package_recomplauncher.py#L52) only forbids ROM extensions and lists bundled patch paths. Do not package from legacy development.
- [Main save-path reset](https://github.com/Neguchads/cdos-nintendods-recomp/blob/33a699174d9aa401fcb66dafb0cd7aea5ad19d2b/patches/ndsrecomp-local.patch#L19664-L19675) clears cached SRAM and detached state when path changes. This is static evidence, not full proof of correct migration.
- [Main manifest](https://github.com/Neguchads/cdos-nintendods-recomp/blob/33a699174d9aa401fcb66dafb0cd7aea5ad19d2b/recomplauncher.json) has 48 settings; verify current doc count and packaged SDK compatibility separately in #73.
- [License review](https://github.com/Neguchads/cdos-nintendods-recomp/blob/33a699174d9aa401fcb66dafb0cd7aea5ad19d2b/docs/LICENSE_REVIEW.md) identifies mixed upstream licensing; no blanket MIT grant. Review permissions and corresponding source requirements before release.

## Proposed safe adoption (requires approval)

1. Freeze legacy release activity; retain current branch/ref and SHA as evidence. No force-push, reset, deletion or public PR from legacy content.
2. Review a clean work branch based strictly on current main, with a fresh tree comparison and provenance inventory. Explicitly authorize clean-source adoption and agree on how to restore the canonical development branch.
3. Transfer only reviewed original documentation/templates and independently verified fixes. Do not merge the legacy tree, publish its artifacts or restore deleted mods.
4. Confirm exact diff, absence of forbidden artifacts in the new tree/package, current license notices, manifest validation, CI and regression results; require human review.
5. Align development and main only after approval of the precise integration method. Preserve history/backup; release from the approved clean baseline only.

## Remaining unknowns

Historical mod permissions are not established; no binary delta inspection or legal clearance is claimed. Exact behavior of the save switch needs runtime validation. Branch protection administration and actual required checks were not verified beyond public branch metadata and the returned empty ruleset list. The audit does not authorize a history rewrite or imply historical release compliance.
