# Project progress

Status labels: NOT STARTED · IN PROGRESS · BLOCKED · AWAITING APPROVAL · APPROVED · COMPLETED

A phase is never marked COMPLETED merely because its documents exist.

## Phase status

| Phase | Name | Status | Gate / what's outstanding | Last updated |
|---|---|---|---|---|
| 1 | Document review and product confirmation | **APPROVED** | Approved by owner 2026-11-27 (`phase-1-approval.md`) | 2026-11-27 |
| 2 | Business validation | **BLOCKED (awaiting external validation)** | Materials ready. No interviews done, no sample data received. Owner chose to build in parallel. | 2026-11-27 |
| 3 | Finalise technical architecture | **APPROVED** | Approved 2026-11-27. Hosting: free tiers for testing; paid provider chosen after completion and testing. | 2026-11-27 |
| 4 | Application foundation | **APPROVED** | Approved 2026-11-27 (`phase-4-foundation-test-report.md`); hardening added (`pre-launch-hardening-report.md`). | 2026-11-27 |
| 5 | Invoice imports and receivables intelligence | **APPROVED** | Approved 2026-11-27. Manual invoice entry and demo data requested as follow-ups. | 2026-11-27 |
| 6 | Real business workflow testing | NOT STARTED | Needs anonymised real data from Phase 2 | — |
| — | 13-week cash-flow forecasting (Release 2) | NOT STARTED | Only after Phase 6 approval | — |

## Log

### 2026-11-27
- Repository initialised with 19 specification documents (commit `d918d93`).
- Phase 1 review produced; 23 decisions raised (commit `1cc8859`).
- Owner approved all Phase 1 recommendations; product named **Vittasynx**; rounding HALF_UP and behaviour threshold (6 invoices / 90 days) applied as recommended defaults. Owner instructed: build the application.
- Phase 1 decisions applied to the source-of-truth documents; master build instruction stored in `docs/00-project/`.
- Phase 2 materials written (interview guide, data requirements and anonymisation procedure, import examples, 7 CSV templates, validation report marked awaiting validation).
- Phase 3 architecture, API design, integrations, database and ADR-001…008 documented; provider options compared with **unverified** cost estimates.
- Phase 4 foundation and Phase 5 receivables modules built (FastAPI + PostgreSQL RLS backend, Next.js frontend).
- Tests: 151 backend tests passed; frontend type check and 3 unit tests passed; production build succeeded; end-to-end browser test passed 11/11 checks.

### 2026-11-27 (later)
- Owner established five non-negotiable principles and tool responsibilities; recorded in `docs/00-project/engineering-principles.md` and wired into `CLAUDE.md`, `AGENTS.md`, `README.md` and a pull request template.

### 2026-11-27 (handoff after Phase 5)
- Owner approved Phases 3–5 and the hardening work; chose **free hosting until completion and testing**, paid hosting afterwards; approved CI and branch protection; asked for dummy data now and manual data entry for real use.
- CI pipeline added (PR #2). Hardening delivered (PR #3): 161 tests pass; E2E passes running as the restricted database role.
- Manual invoice entry (PR #4) and demo organisation (PR #5) built; 177 backend tests and 13/13 E2E checks pass.


### 2026-11-30
- Owner instructed: merge PRs #1–#5. Merged in order with merge commits after CI passed on each; `main` (8d7d1e2) is identical to the tested branch and CI passed on `main`.
- Branch protection could not be set from the agent session (GitHub API write blocked); owner to enable it in GitHub settings.
- Owner chose Render + Supabase for free test hosting and Brevo for email. Deployment files and guide prepared (PR #6); full deployment rehearsed locally (Supabase-style roles, Render start sequence, restricted runtime role, E2E 13/13).

### 2026-12-01
- Free test environment live: web https://vittasynx-web-gai6.onrender.com, API https://vittasynx-api-gai6.onrender.com (Render, Singapore), Supabase `vittasynx-test` (ap-southeast-2). Migrations to 0005 applied by `vittasynx_migrator`; 21 tables, forced RLS on 11 tenant tables; app connects as `vittasynx_app`.
- First deploys failed: database links not set, then a password containing `@` broke the link. Owner rotated the database passwords to letters and digits. PR #8 makes staging/production fail fast with a clear message when the link is missing.
- Two-factor setup now shows a QR code (owner request). Dependency `qrcode.react` 4.2.0 (ISC, no runtime dependencies): renders locally, so the TOTP secret is not sent to any third-party QR service.
- Next: owner signs up, verifies email, enables two-factor; then live checks of demo org, import and reports.

## Open items carried forward
- Owner decisions: hosting providers and region, email provider, budget, RPO/RTO (ADR-008); confirm synchronous imports (ADR-004).
- Before staging: rate limiting, MFA recovery codes, S3-compatible storage adapter, email provider adapter, split DB roles, external security review.
- Legal review of privacy obligations for Australia and Nepal (before pilot).
- Phase 2 interviews and anonymised sample data (feeds Phase 6).
