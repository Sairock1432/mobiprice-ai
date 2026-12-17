# MobiPrice AI Deployment Report

**Version:** 1.1.0
**Status as of 2026-12-17:** Deployment-ready project files are committed and pushed to `Sairock1432/mobiprice-ai`. Render dashboard access remains unauthenticated in the deployment browser; no cloud build or service has been created.

## Final cloud deployment status

- GitHub account authorization: **verified**. Git Credential Manager lists `Sairock1432`.
- Requested repository: [Sairock1432/mobiprice-ai](https://github.com/Sairock1432/mobiprice-ai); commit `c98263d9ffb040d9e743b21cbbaaacb0a8a56104` is on `main`.
- Remotes: original `origin` remains `https://github.com/Sreedakm/flipkart_smartphone_eda.git`; separate `deployment` remote points to `https://github.com/Sairock1432/mobiprice-ai.git`.
- Publication checks: `render.yaml`, the 6.8 MB model artifact, and required CSV dataset are present on GitHub. `data/mobiprice.db` returns 404; `.env`, session secret, coverage output, `node_modules`, and virtual environments were excluded. No credential/private-key patterns were found in backend/frontend/docs scans.
- Redistribution: user reports documented permission/licensing for source code, dataset, and model that covers publication and hosting; the documents were not independently reviewed. Upstream GitHub has no published license metadata (license endpoint 404).
- Render account/service: **not connected or created**. The dashboard still displays its login screen.
- Cloud build/deployment/public URL: **not started**; no public app or health URL exists.
- Plan: `render.yaml` requests Render `free`; no paid resource was enabled.
- Production secret: configuration requests Render-generated `SESSION_SECRET`; no secret was created or configured in Render.
- Health path: configured as `/api/health`, but not cloud-tested.
- Memory: not measured. Free plan memory is listed as 512 MB; application fit is unverified.
- Storage: SQLite would be on ephemeral storage without a persistent disk; history may be lost after restarts/redeployments.

Manual action required: sign in to `https://dashboard.render.com` using GitHub, authorize access to `Sairock1432/mobiprice-ai`, then create a Blueprint from the repository and review `render.yaml`. Keep the service on `free`; do not approve any paid resource. The manifest generates `SESSION_SECRET` and uses `/api/health`. Do not send credentials or verification codes in chat.

## Verified

- Docker CLI: 29.10.2; Docker Compose: v5.8.1.
- `docker compose config`: passed.
- Backend regression tests: 13 passed using an isolated temporary SQLite database.
- Frontend tests: 5 passed.
- TypeScript and Vite production build: passed.
- Built frontend served by the local FastAPI app: all seven pages visited; real prediction, history, comparison, analytics, model insights, theme toggle, and 390×844 viewport passed; 12 API calls, zero API failures, zero console errors. This was not a Docker test.
- Dockerfiles now use a runtime-only dependency list; training/test dependencies such as CatBoost, XGBoost, pytest, and httpx are omitted from the production image.
- Separate browser clients cannot list, read, or delete another client's prediction by forging the legacy `X-Owner-ID` header.
- Prediction history now uses a server-signed HttpOnly browser-session cookie.

## Not Verified

- Windows reports `VirtualizationFirmwareEnabled=False`, `SecondLevelAddressTranslationExtensions=False`, and `VMMonitorModeExtensions=False`. `HypervisorPresent=True`; WSL status commands return usage text rather than a working WSL 2 status.
- Docker Engine readiness checks do not complete. `docker info`, `docker run --rm hello-world`, image build, Compose startup, health checks, and container persistence were not verified.
- An existing Python 3.12 process (PID 21412) listens on host port 8000; it was left untouched. Compose is configured to publish the container API on 8001 instead.
- No local Docker frontend URL is currently serving the application.
- Render account authorization, resource use/memory fit, cloud deployment, HTTPS, and public workflows have not been tested.
- Render's pricing page lists 512 MB RAM on the free service; actual application memory consumption has not been measured.
- Prior project notes state dataset/model redistribution rights were confirmed by the project owner; the upstream repository has no GitHub license metadata, and the claim could not be independently verified.
- The user requested publication to `Sairock1432/mobiprice-ai`, but GitHub authentication remains blocked. No repository was created and no changes were pushed.
- The existing Git remote still points to `Sreedakm/flipkart_smartphone_eda`; it was not modified or pushed to.

## Security Limitation

The signed HttpOnly cookie blocks caller-chosen owner IDs and isolates separate browser clients. This is anonymous session isolation, not user-account authentication; anyone obtaining a visitor's cookie can act as that session.

No public URL is claimed.
