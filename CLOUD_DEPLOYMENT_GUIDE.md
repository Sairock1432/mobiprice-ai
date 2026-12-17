# MobiPrice AI Cloud Deployment

**Status (2026-12-17): not deployed.** No public HTTPS URL exists. The existing `render.yaml` requests a free Docker Web Service, points at the root `Dockerfile`, sets `/api/health` as its health check, and asks Render to generate `SESSION_SECRET`. The application serves the built React frontend and FastAPI API from one service.

## Required authorization and account access

The user reports having written redistribution/hosting permission for upstream-derived source code and licensing/permission for the dataset and model covering publication and hosting; the documents were not independently reviewed. The upstream GitHub repository has no published license metadata (the GitHub license endpoint returned 404).

The operator must sign in to GitHub as `Sairock1432` and authorize repository creation/push, then sign in to Render and authorize the GitHub connection. Although the operator reported completing sign-in, the deployment browser remained on the GitHub and Render login pages. GitHub CLI (`gh`) is not installed. Do not send passwords, tokens, or verification codes in chat.

The original Git remote remains `https://github.com/Sreedakm/flipkart_smartphone_eda.git`; do not push to it. The requested target `https://github.com/Sairock1432/mobiprice-ai` returned 404 when checked, so its existence or ownership could not be verified.

1. After rights clearance, create/authorize `Sairock1432/mobiprice-ai` without changing the existing `origin` remote.
2. Open the Render dashboard and choose **New > Blueprint**.
3. Select the repository and review/approve a free Web Service; do not approve paid resources.
4. Keep the Docker build context at repository root.
5. Keep the generated `SESSION_SECRET` private; frontend API calls use same-origin `/api` routes.
6. Verify `/api/health` and run real predictions.

The free Render filesystem is ephemeral. SQLite durability is not guaranteed across restarts or redeployments. The API uses a server-signed, HttpOnly browser session cookie to isolate prediction history; a caller-chosen owner header is ignored. This is anonymous browser-session isolation, not account authentication. A stolen/copied cookie remains a bearer credential.

The Render pricing page currently lists 512 MB RAM for its free service: [Render pricing](https://render.com/pricing). Actual application memory has not been measured, so suitability for that plan is unverified.

The source repository has no published license metadata and the checked-in documentation only identifies Kaggle as the dataset source. Dataset/model redistribution rights cited in existing project notes have not been independently verified.

No Render service has been created or deployed. `render.yaml` requests the free plan, but application memory fit has not been measured. Docker Engine readiness remains unverified; cloud build, startup, HTTPS, health, browser workflows, and public predictions have not been tested.
