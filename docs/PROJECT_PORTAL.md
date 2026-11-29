# Interactive documentation contract

[Open portal source](project-portal.html) · [Engineering plan](PROJECT_ENGINEERING.md) · [Main feature assurance policy](https://github.com/Neguchads/cdos-nintendods-recomp/blob/33a699174d9aa401fcb66dafb0cd7aea5ad19d2b/docs/FEATURE_ASSURANCE.md).

## Design

- Generative UI: generate repeated cards, subsystem rows and issue lists from structured source data; not autonomous AI code generation or a live agent.
- Interactive data visualization: scope-aware metrics and bars, filters, and SVG conceptual viewport simulation. Catalog metrics use the existing method, not effort, release readiness or test pass rate.
- Component-based UI: reusable DOM card, status, chart and checklist functions; semantic HTML, CSS Grid and responsive breakpoints. No external frameworks or network dependencies.
- Reactive UI: shared search, status/group filters and local QA checklist state; derived rendering and export. Checklist state is session-only and never writes GitHub or changes official status.

## Source of truth and refresh

The HTML is a self-contained offline **snapshot**, built from the exact main registry blob `a09312613f36162003e0792712fa8637d3d4647b` at `33a699174d9aa401fcb66dafb0cd7aea5ad19d2b` and open issue metadata fetched on 2026-11-29. Its registry payload preserves original data and baseline; phase and QA entries are proposals traceable to #72/#73 and the engineering plan. GitHub issue links open the actual tracker; no live sync. Do not edit feature status in HTML. The existing quality generator on main remains canonical. On a separately authorized clean-source branch, integrate an HTML output into `tools/quality/generate-dashboard.mjs`, source issue metadata from a reviewed dated snapshot and regenerate deterministically alongside SVG/Markdown/JSON. Add browser smoke tests and CI consistency checks before claiming automatic regeneration. No duplicated manual percentages.

## Usage

GitHub renders Markdown but does not execute JavaScript in repository file previews. Download the HTML file and open it locally in a modern browser; a future explicitly approved GitHub Pages deployment could serve it as a website. No external requests are necessary to render; source links require connectivity. Use the filters to explore registry entries, the viewport lab to inspect conceptual transforms, and the QA checklist to export a local run template. No credentials or private information required. Exported checklist completion is not evidence of a pass.

## Acceptance and maintenance

- [ ] Browser smoke test at desktop and small viewport, keyboard navigation, contrast and reduced motion.
- [ ] Verify filtered counts, empty state, source links, slider behavior, QA export and no network dependency.
- [ ] Compare generated aggregate metrics with canonical registry outputs; never infer runtime success.
- [ ] Review snapshot timestamp, issue links, evidence and licensing before publication.
- [ ] After authorized baseline reconciliation, add deterministic generator integration and tests. Update HANDOFF and ROADMAP with verified outcomes.

This portal is documentation only. The runtime's shared C++/Dear ImGui design remains #65 and is not replaced by HTML. No public PR or deployment is authorized from legacy development (#73).

## Offline consistency checker

Run `node tools/quality/check-project-portal.mjs` from this checkout. Optionally pass the exact canonical registry JSON path from a reviewed main checkout to compare data. The checker validates embedded schema basics, unique IDs, issue/roadmap references, QA rows, source metadata, local navigation anchors and JavaScript syntax; it does not execute browser interactions or establish runtime test success. Integrate it into the canonical generator and non-release CI only after clean baseline adoption (#72/#73).
