# Branch protection proposal — approval required

PROPOSED ONLY. No administrative changes authorized or applied. API observation 2026-12-02: main and development protected=false; rulesets empty. Confirm current permissions, plan support and exact check names before applying.

| Control | development | main |
| --- | --- | --- |
| PR required | Yes, no direct writes | Yes, maintainer-only promotion |
| Fresh base | Require up-to-date branch and exact candidate evidence | Same |
| Required checks | Python & Manifest (ubuntu-latest), Python & Manifest (windows-latest), Clean-Room Guard, Shell & Patch Lint, Native source unit tests (ROM-free), Analyze (python), Analyze (c-cpp), Audit workflow security, dashboard, quality / python-quality where present | Same only after required jobs exist on main |
| Reviews | Resolve conversations; independent approval for runtime/security; narrowly scoped docs/test solo review only if platform supports and maintainer approves | Human approval and independent review where required |
| Force-push/delete | Block | Block |
| Bypass | No broad automation/admin bypass; separate emergency policy approval | No agent bypass |
| Releases | No agent publication | Human approval and distribution evidence |

Before applying: inventory exact check contexts, account for allowed conditional skips, test on development before main, ensure no solo-maintainer deadlock, document rollback. If required independent review unavailable, keep PR blocked. Do not require missing check contexts. Do not change scopes, secrets, workflow permissions, rulesets or bypass lists automatically. Human QA evidence remains separate from branch rules. Require explicit approval for administrative settings and any state-ref protection.
