# Ishank Mishra — Portfolio

**[Live Demo](https://ishank-dev-portfolio.vercel.app/) · [API health](https://ishank-dev-portfolio.vercel.app/api/health)**

The React 18 portfolio combines a filterable project showcase, an interactive terminal, a local keyword assistant and a private contact form. The project index follows the selected category. The guide matches keywords locally against the same profile data. Edit the portfolio content in `src/data/profile.ts` and the interactions in `src/App.jsx`.

## Next-stage engineering

[Engineering roadmap](ROADMAP.md)

1. **Hardening** — Handle ambiguous inbox submissions and retire simulated status claims.
2. **Delivery** — Test the Vercel API and GitHub Pages client together before release.
3. **Measurement** — Compare submission reliability and mobile rendering across both origins.
4. **Expansion** — Publish timestamped project health and source-linked answers.

## Run the full application

Use Node 20 or newer and npm. Run `npm run dev` after installing dependencies for local UI work. The static preview does not provide the FastAPI inbox. For contact testing, use the combined build below with a dedicated PostgreSQL database and a Python virtual environment.

```sh
npm ci
npm run build
python -c "import shutil; shutil.copytree('dist', 'inbox/web', dirs_exist_ok=True)"
cd inbox
python -m pip install -r requirements.txt
```

Set `DATABASE_URL` in the server environment to a private PostgreSQL connection with TLS. The account needs permission to initialize the inbox table and its index. Start `python -m uvicorn main:app` from the inbox directory and open [localhost on port 8000](http://localhost:8000). Use that exact hostname for the local form origin check.

## Verify the inbox

1. Check `GET /api/health` for a connected database. Use a disposable local database for tests.
2. Send a fictional message. Confirm one row in the private database using the query below.
3. Select **Withdraw message** before leaving the page. The one-time receipt stays in page memory. Verify that the row disappeared.

```sql
SELECT sent_at, name, email, message FROM inbox ORDER BY sent_at DESC
```

The server stores messages for owner review and sends no email. It accepts up to four retained messages per address and 60 overall per rolling hour. A daily Vercel cron at 03:00 UTC calls `/api/maintenance` to remove messages older than 30 days. Configure a random `CRON_SECRET` server-side. Health checks are read-only. Retries of unchanged drafts reuse a random withdrawal receipt held in page memory.

For a regression test, install HTTPX in the Python environment and set `TEST_DATABASE_URL` to a disposable PostgreSQL instance with schema creation rights. Run `python -m unittest test_inbox` in `inbox/` after the frontend build. Avoid putting personal data or receipts in logs.

## Release

Deploy a clean copy of `inbox/` including the freshly generated `web/` directory with the FastAPI preset on Vercel. Use separate server-side database settings for production, preview and development. Keep credentials outside the client bundle.

The [Pages edition](https://ishank2301.github.io/) builds via [deploy-pages.yml](.github/workflows/deploy-pages.yml) on pushes to main or manual dispatch. This workflow publishes the Vite build only. On that hostname, `src/Inbox.tsx` sends requests to the Vercel service. Keep the Pages origin in the API allowlist and verify a form submission after either release.

The [AI/ML portfolio](https://ishank2301.github.io/ai-engineer-portfolio/) is hosted separately. Preserve its redirect in `public/ai-engineer-portfolio/index.html`. Leave `VITE_BASE` unset for the root site.

## Contributing

Keep public profile details in the data file. Check navigation, keyboard access, mobile layout and the inbox flow before opening a pull request. Include screenshots for visual changes and omit private messages.

## Phase 2 operations

Set POSTGRES_PASSWORD to a random alphanumeric local value. Run `docker compose up -d --build --wait app` then `docker compose --profile test run --build --rm browser`. Open http://localhost:8000. The local database is disposable and resets on shutdown. Stop with `docker compose down -v`.

CI builds the client from the lockfile, validates the release allowlist and exercises contact, withdrawal and browser behavior. Run `python checks/release.py release` after compiling to reproduce the combined artifact. The manual preview job uses GitHub environment preview, variables VERCEL_ORG_ID and VERCEL_PROJECT_ID and secret VERCEL_TOKEN. An authenticated local Vercel CLI can deploy the same release directory without a CI token.

Verify an isolated preview with a synthetic submission and withdrawal. Stage the same files with production environment settings and check health before aliasing. Promote the previous Vercel URL for rollback, retaining the compatible inbox schema. Restore a prior Pages artifact independently if applicable. Never include an environment file in the artifact.

### Verified delivery workflow

Run the workflow on the default branch. Dispatch builds a protected preview after tests pass. Select the promotion input only for a production release. The delivery job uses the same tested artifact, checks the preview, stages production without moving the alias, verifies readiness and promotes the candidate. Set VERCEL_PROJECT_ID and VERCEL_ORG_ID as GitHub variables and provide a scoped VERCEL_TOKEN secret through the selected preview or production environment. These credentials are unnecessary for pull-request checks. If a release must be reversed, promote the previous verified deployment with its compatible storage settings.
