# MobiPrice AI — Final Verification Report

## Verification Date
2026-12-16

## Dataset Verification

| Stage | Records |
|---|---:|
| Raw records | 33,600 |
| Specification variants, including price | 698 |
| Variants after valid price filter | 633 |
| Variants after plausibility filters | 537 |

The 161-record reduction from 698 to 537 is:

- 65 records removed by specification/plausibility checks
- 96 records removed after comparison of the audit stages, including implausible RAM/ROM/battery/display/specification combinations

The audit is reproducible through [backend/ml/audit.py](backend/ml/audit.py) and [backend/artifacts/dataset_audit.json](backend/artifacts/dataset_audit.json).

Actual raw brands: 42. Final cleaned brands: 21. The reported legacy value of 34 brands was not verifiable against the current raw/cleaned CSV and is not used as a current fact.

## Model Verification

The existing Random Forest artifact was preserved as `mobiprice_model_v1.0.0.joblib`. CatBoost was evaluated and included in model comparisons.

| Model | Held-out R² | MAE | RMSE | MAPE | 5-fold grouped CV R² |
|---|---:|---:|---:|---:|---:|
| Random Forest | 0.8751 | ₹4,384.77 | ₹6,292.60 | 17.57% | 0.6003 ± 0.3409 |
| CatBoost | 0.7363 | ₹5,205.76 | ₹9,145.17 | 18.88% | 0.7685 ± 0.0915 |
| HistGradientBoosting | 0.8711 | ₹4,045.84 | ₹6,394.41 | 18.59% | 0.6945 ± 0.1194 |

Random Forest was retained because it has substantially better held-out R² and RMSE than CatBoost. CatBoost was not selected because its CV stability did not justify the worse held-out error on this small, grouped dataset.

### Conformal-style interval evidence

- Target coverage: 90%
- Independent grouped calibration rows: 102
- Empirical final-test coverage: 90.09%
- Radius: ₹10,119.53

The empirical coverage result is evidence-based, but the small final test/calibration partitions limit confidence in broad generalization.

## Bundle Verification

Before optimization: 863.33 kB JavaScript bundle.

After optimization:

- Index: 239.44 kB
- Chart chunk: 480.02 kB
- Motion chunk: 145.28 kB
- Rolldown runtime: 0.77 kB

The index bundle was reduced by 72.4%. Manual chunking removes the Vite large-bundle warning.

## Testing

- Backend: 12 passed
- Frontend Vitest: 1 passed
- Playwright: 2 passed
- Python compilation: passed
- TypeScript and production build: passed
- Git diff check: passed
- Filtered analytics API: passed after NaN handling fix
- Unsupported-brand API: passed
- Real prediction API: passed
- SQLite persistence: verified through API workflow
- Backend coverage: 82% statements across 276 statements
- Frontend coverage: 12.15% statements in the current single component test; broad page interaction remains covered by Playwright

## Browser Verification

Actual Chromium captures are stored in [docs/screenshots](docs/screenshots/).

Verified viewports:

- 1440 × 900
- 1280 × 720
- 768 × 1024
- 390 × 844

Verified themes: dark and light.

## Docker

Docker Desktop and Compose are installed (29.10.2 and v5.8.1). `docker compose config` passes, but runtime verification is blocked: Windows still reports firmware virtualization disabled and Docker commands time out. No containers or hello-world result are claimed. Host port 8000 is occupied by a Python 3.12 process; Compose maps the API to host port 8001 instead.

Local Docker Engine verification was intentionally skipped for the final cloud deployment attempt as requested.

## Local production frontend verification (non-Docker)

- Built Vite frontend served by local FastAPI: all seven pages loaded.
- Real prediction, history, comparison, analytics and model insights workflows passed.
- Theme toggle and 390 × 844 viewport passed.
- 12 API calls observed; 0 API failures and 0 browser console errors.
- This test used a temporary SQLite database and does not verify Docker networking or volume persistence.

## Security and Limitations

- CORS is configurable.
- Pydantic validates numeric and categorical payload fields.
- Unsupported brands and processor families are rejected.
- Filtered analytics replaces invalid correlation values with finite zeros.
- Price intervals are calibrated estimates, not guarantees.
- CatBoost/CatBoost runtime is additional dependency weight.
- The upstream repository has no published license metadata; GitHub's license endpoint returned 404. The user reports documented permission/licensing for source, dataset, and model covering publication and hosting; the documents were not independently reviewed.
- Cross-client tests reject history list/detail/delete attempts even when a caller forges `X-Owner-ID`; history uses a signed HttpOnly cookie. This is not account authentication.
- Route-level React.lazy loading was not implemented; chart and motion dependencies are manually split but the complete page modules are still in the main bundle.

## Release Verdict

LOCAL APPLICATION VERIFIED — CLOUD DEPLOYMENT BLOCKED BEFORE PUBLISHING.

As of 2026-12-17, GitHub CLI is not installed, the deployment browser remains on GitHub's sign-in page and Render's login page, `Sairock1432/mobiprice-ai` was not found publicly, and no Render service exists. The original `origin` remote remains unchanged and was not pushed. `render.yaml` requests a free service, generated `SESSION_SECRET`, and `/api/health`, but these settings have not been exercised in Render. The free service's listed 512 MB RAM has not been measured against application usage. No public HTTPS URL is available.

Cookie implementation review: session IDs are server-signed; cookies are `HttpOnly` and `SameSite=Lax`, and are marked `Secure` when the request/proxy indicates HTTPS. Existing tests verify history isolation between separate clients. No live HTTPS cookie behavior or cloud isolation test has been performed. Render free filesystem storage is ephemeral; SQLite history is not durable across instance replacement/redeploy.

## Phase 3 Results

- All seven frontend routes are separate lazy modules.
- Final index bundle: 216.57 kB.
- Backend tests: 13 passed; coverage was not collected in the latest run.
- Frontend Vitest: 5 passed; coverage 64.39% statements and 80.61% lines.
- Playwright: 2 passed across desktop/laptop/tablet/mobile and dark/light themes.
- TypeScript/Vite production build passed.
- A new local production-frontend browser workflow passed all seven pages and the main prediction/analytics/compare/history flows.
- Docker Engine, image build, container workflows and Render deployment remain unverified.
