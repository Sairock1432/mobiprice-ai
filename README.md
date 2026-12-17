# MobiPrice AI

**Version:** 1.1.0

MobiPrice AI is a production-style smartphone price-estimation application built from the Flipkart smartphone EDA repository. It combines real machine-learning inference, market analytics, SQLite prediction history, a FastAPI backend and a responsive React interface.

## Features

- Real Random Forest price prediction in Indian rupees
- Residual-calibrated predicted price range
- Seven responsive application pages
- Dark and light themes
- Live market analytics from the cleaned dataset
- Two-smartphone comparison
- Model metrics and feature importance
- SQLite prediction history isolated by a signed HttpOnly browser-session cookie
- CSV export
- Swagger API documentation
- Docker deployment configuration

## Screenshots

Screenshots are available in [docs/screenshots](docs/screenshots/).

## Technology Stack

- Frontend: React 19, Vite, TypeScript, Tailwind CSS, Framer Motion, Recharts
- Backend: Python, FastAPI, Pydantic, SQLAlchemy, SQLite
- Machine learning: Pandas, NumPy, Scikit-learn, XGBoost, Joblib
- Testing: Pytest, Vitest, Testing Library, Playwright

## Dataset

The raw dataset is [data/flipkart_mobiles_dataset_2026.csv](data/flipkart_mobiles_dataset_2026.csv).

- Raw records: 33,600
- Final cleaned variants: 537
- Brands: 21
- Exact duplicates removed: 32,902
- Specification duplicates removed: 30,084
- Invalid price records removed: 1,464
- Invalid specification records removed: 1,515

The cleaning and data dictionary are documented in [backend/artifacts/dataset_audit.json](backend/artifacts/dataset_audit.json).

Rating and review fields are excluded from inference to prevent marketplace engagement leakage.

## Windows Setup

Open PowerShell in the repository root.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
python -m pip install -r requirements.txt
```

Install frontend dependencies:

```powershell
Set-Location frontend
npm install
Set-Location ..
```

## Train the Model

```powershell
python backend\ml\train.py
```

Training outputs:

- `backend/artifacts/mobiprice_model.joblib`
- `backend/artifacts/model_metadata.json`
- `backend/artifacts/feature_schema.json`
- `backend/artifacts/model_comparison.csv`
- `backend/artifacts/residuals.csv`
- `backend/artifacts/mobiprice_cleaned.csv`
- `backend/artifacts/dataset_audit.json`

## Run the Application

Start the backend:

```powershell
Set-Location backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Start the frontend in another PowerShell window:

```powershell
Set-Location frontend
npm run dev -- --host 127.0.0.1
```

Open `http://127.0.0.1:5173`. API documentation is at `http://127.0.0.1:8000/docs`.

## Docker

```powershell
docker compose up -d --build
```

Open `http://localhost:8080`. The backend is available at `http://localhost:8001` because host port 8000 is occupied.

Detailed setup instructions are in [DOCKER_SETUP_GUIDE.md](DOCKER_SETUP_GUIDE.md). Cloud deployment instructions and the current deployment status are in [CLOUD_DEPLOYMENT_GUIDE.md](CLOUD_DEPLOYMENT_GUIDE.md) and [DEPLOYMENT_REPORT.md](DEPLOYMENT_REPORT.md).

**Public deployment:** The application source has been pushed to [Sairock1432/mobiprice-ai](https://github.com/Sairock1432/mobiprice-ai) at commit `c98263d`. No public HTTPS deployment is available because the Render dashboard remains unauthenticated in the deployment browser; cloud build and live verification have not started. The upstream repository has no published license metadata. The user reports written permission/licensing for code, dataset, and model; the documents were not independently reviewed.

## API Endpoints

- `GET /api/health`
- `GET /api/dataset/summary`
- `GET /api/features`
- `GET /api/brands`
- `POST /api/predict`
- `POST /api/compare`
- `GET /api/analytics`
- `GET /api/models/metrics`
- `GET /api/models/feature-importance`
- `GET /api/models/residuals`
- `GET /api/predictions/history`
- `GET /api/predictions/history/{id}`
- `DELETE /api/predictions/history/{id}`
- `DELETE /api/predictions/history`
- `GET /api/predictions/export`

## Tests

```powershell
python -m pytest backend\tests -q
Set-Location frontend
npm test
npm run build
.\node_modules\.bin\playwright.cmd test --reporter=line
Set-Location ..
```

## Docker

```powershell
docker compose up -d --build
```

The Docker frontend calls the API through same-origin `/api` routes. SQLite uses the existing `data` directory as a persistent host bind mount. Prediction history is scoped by a server-signed HttpOnly browser cookie; this does not provide named user accounts.

## Model Evaluation

The final selected model is Random Forest.

| Metric | Result |
|---|---:|
| R² | 0.8751 |
| MAE | ₹4,384.77 |
| RMSE | ₹6,292.60 |
| MAPE | 17.57% |
| Median absolute error | ₹2,675.04 |
| Five-fold grouped CV R² | 0.6003 ± 0.3409 |

The holdout split is 20% by normalized model-family group. This prevents closely related smartphone variants from leaking across the train/test boundary.

## Architecture

```mermaid
flowchart LR
    A[React Frontend] --> B[FastAPI REST API]
    B --> C[Joblib ML Pipeline]
    B --> D[SQLite Prediction History]
    B --> E[Pandas Analytics Data]
```

```mermaid
flowchart TD
    A[Raw CSV] --> B[Audit and Normalize]
    B --> C[Specification Dedupe]
    C --> D[Leakage-safe Group Split]
    D --> E[Preprocessing Pipeline]
    E --> F[Model Comparison]
    F --> G[Random Forest Artifact]
```

## Known Limitations

- Small cleaned-model sample size may reduce generalization.
- Processor text is grouped into broad families.
- Launch timing, promotions and regional demand are not modeled.
- Price ranges are residual-calibrated estimates, not statistical guarantees.
- The original dataset source/license could not be reconstructed beyond repository and Kaggle references. Redistribution permission for the dataset, model, and upstream-derived code has not been independently verified.
 - Phase 2 grouped CV differs from held-out R²; both metrics are reported rather than conflated.
 - Docker configuration parses, but container build/runtime verification remains blocked until Docker Engine is ready.
 - CatBoost was evaluated but Random Forest remained selected because of better held-out error.
 - All seven frontend pages use React.lazy route modules; frontend statement coverage remains below the aspirational 80% target.

## Legacy EDA

The original scripts remain available:

- `eda.py`
- `charm_pricing.py`
- `rating_analysis.py`
- `spec_regression.py`
- `dashboard.py`
