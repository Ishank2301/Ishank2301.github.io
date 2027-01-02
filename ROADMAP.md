# Portfolio engineering roadmap

[Setup and current behavior](README.md) · [Live application](https://ishank-dev-portfolio.vercel.app/) · [API health](https://ishank-dev-portfolio.vercel.app/api/health)

The same React site reaches its inbox through two paths. The Vercel client uses relative API requests. GitHub Pages calls the Vercel service across origins. Treat both paths as release requirements for the proposed work.

## Phase 1 · Immediate hardening and technical debt

- [x] Replace the rotating operational claims in `LiveProjectSignal` in `src/App.jsx` with project facts from `src/data/profile.ts`. Label the local keyword assistant clearly. Check answers against the linked project READMEs, especially the current scope of MediAgent.
- [x] Add a client submission identifier in `src/Inbox.tsx` and enforce idempotent inserts in `inbox/main.py`. A timeout after a committed insert must leave the sender able to retry and withdraw the original message.
- [x] Split retention work out of the health probe. Run an idempotent scheduled purge and keep readiness read-only. Update the form notice and README together when the policy changes.

**Acceptance** — Simulate a response lost after a commit. A retry creates no duplicate, withdrawal removes one message and a second request cannot delete an unrelated message. A health check leaves table contents unchanged after the change.

**Phase 1 verification** — Retrying one submission reuses its receipt. The scheduled purge is separate from readiness. See `inbox/test_inbox.py` for the PostgreSQL regression suite.

## Phase 2 · Production infrastructure and CI/CD

- [x] Use a multi-stage Dockerfile with a locked npm build and a non-root Python runtime that copies `dist/` into the service’s web directory. Add Docker Compose for PostgreSQL, a health-checked service and browser tests. Initialize a disposable database on every CI run.
- [x] Extend the GitHub Actions workflow in `.github/workflows/deploy-pages.yml` with client linting, Python linting, API tests and `npm run build`. Add an independent Vercel preview job. Validate preflight and POST from the Pages origin as well as same-origin requests. Keep database credentials on trusted server jobs.
- [ ] Publish the API before the Pages client when changing the protocol. Test compatibility with the previous client. Verify the nested AI portfolio redirect, then promote the new Pages artifact. Rehearse reverting each surface independently.

**Acceptance** — Both origins pass send and withdrawal with isolated test data. A disallowed origin cannot submit. A failed API check prevents publishing a dependent client.

**Phase 2 verification** — The combined service and Pages workflow passed the inbox contract against an isolated database. The previous client payload still works. The live nested Pages path redirected successfully. An independent production rollback drill remains outstanding.

## Phase 3 · Observability and benchmarking

- [ ] Record request ID, deployment, route, origin category, response class and database time in structured events. Exclude names, addresses, message bodies and receipts. Track accepted submissions, validation failures and withdrawals separately.
- [ ] Benchmark cold and warm inbox calls alongside first mobile render, keyboard navigation and reduced-motion rendering. Store five-run medians with commit and browser versions. Alert on sustained submission failures and compare p95 database time with the accepted baseline.

**Acceptance** — A test outage produces a visible alert with a request ID. The seeded message never appears in logs. Display the two hosting origins separately when comparing availability.

## Phase 4 · Advanced feature expansion

- [ ] Add a deployment-backed project directory with an allowlist of public project URLs and a scheduled health collector. Store last successful check time, observed HTTP status and source revision. Mark stale observations explicitly.
- [ ] Use the same curated metadata to answer portfolio questions with repository links. Add a feedback action for outdated answers. Store a project ID and reason code only, with owner review before any published correction.

**Acceptance** — A failed probe never displays a green signal. A stale result shows the last check time. Updating one project entry refreshes its card and assistant answer without editing two sources.
