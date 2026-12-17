# MobiPrice AI — Final Project Report

**Project version:** 1.1.0

## 1. Project Title
MobiPrice AI — Intelligent Smartphone Price Prediction System

## 2. Abstract
MobiPrice AI transforms a smartphone EDA repository into a full-stack prediction application. It audits 33,600 raw records, performs leakage-safe cleaning and grouped model evaluation, serves real predictions through FastAPI and presents the system through a responsive React interface.

## 3. Introduction
Smartphone prices vary according to specifications, brand, processor capability and market positioning. This project estimates market value by combining cleaned historical listings with supervised regression.

## 4. Problem Statement
The original repository was a collection of standalone analysis scripts, had a dataset filename mismatch and could not provide persistent, validated prediction workflows.

## 5. Objectives
The objectives were real price inference, responsive UI, market analytics, comparison, history persistence, model transparency and reproducible automated verification.

## 6. Existing System
The legacy system contained EDA scripts, generated figures and a Streamlit dashboard. It used 633 cleaned listings and did not provide a dedicated production API or React application.

## 7. Proposed System
The proposed system uses a FastAPI backend, SQLite database, Joblib model artifact and React frontend. Prediction requests are processed by a real scikit-learn pipeline.

## 8. Existing Problems and Resolution

| Problem | Resolution |
|---|---|
| Dataset filename mismatch | Default loader supports both known filenames |
| Missing Streamlit dependency | Added Streamlit to requirements |
| Unicode encoding failures | UTF-8-safe artifacts and PowerShell-compatible reporting |
| Aggressive duplicate removal | Specification-key deduplication and variant audit |
| Limited machine-learning features | Eight supported hardware/brand/processor features |
| Basic dashboard | Premium React pages and interactive charts |
| No prediction API | FastAPI with Pydantic schemas |
| No persistent history | SQLAlchemy and SQLite |

## 9. Hardware and Software Requirements
Windows 11, Python 3.12, Node.js 26, npm 11, 8 GB RAM recommended, modern browser and optional Docker.

## 10. Technology Stack
React, TypeScript, Vite, Tailwind CSS, Framer Motion, Recharts, FastAPI, Pydantic, SQLAlchemy, SQLite, Pandas, NumPy, Scikit-learn, XGBoost and Joblib.

## 11. Architecture

```mermaid
flowchart LR
    U[Browser] --> F[React UI]
    F -->|REST JSON| A[FastAPI]
    A --> P[Joblib Prediction Pipeline]
    A --> Q[Pandas Analytics]
    A --> S[SQLite]
```

## 12. Application Workflow
The user enters hardware specifications, FastAPI validates the request, the preprocessing pipeline transforms features and the selected model predicts an INR price. A residual-derived range and similar listings are returned; the request is stored in SQLite.

## 13. Dataset Description
The dataset contains model, brand, price, rating, rating/review counts, RAM, storage, battery, display, camera and processor fields.

## 14. Preprocessing
Brand names are normalized, camera strings are parsed to leading MP values, processor strings are mapped to broad families and model-family identifiers are derived for grouped splitting.

## 15. Duplicate Investigation
There were 32,902 exact duplicate records. Specification-key deduplication removed repeated rows with the same model, brand, hardware, processor and price. Invalid prices and implausible specifications were also removed. The final cleaned artifact contains 537 variants.

## 16. Raw versus Cleaned Statistics

| Metric | Value |
|---|---:|
| Raw records | 33,600 |
| Cleaned records | 537 |
| Final brands | 21 |
| Final features | 15 |
| Invalid price records | 1,464 |
| Invalid specification records | 1,515 |

## 17. Feature Engineering
The model uses RAM, ROM, battery, display, rear camera, front camera, brand and processor family. Rating and review fields are excluded.

## 18. Algorithms
Dummy Regressor, Linear Regression, Ridge, Lasso, Decision Tree, Random Forest, Extra Trees, Gradient Boosting, HistGradientBoosting, XGBoost and CatBoost.

## 19. Training Methodology
A 20% held-out split was performed with model-family groups. Five-fold grouped cross-validation was added for every candidate. Preprocessing was fitted inside scikit-learn pipelines.

## 20. Data Leakage Prevention
Selling price, price-derived segments and marketplace engagement fields were excluded. Grouped splitting kept model-family variants from crossing train/test boundaries.

## 21. Model Comparison

| Model | R² | MAE | RMSE | MAPE |
|---|---:|---:|---:|---:|
| Dummy | -0.0495 | ₹10,707 | ₹18,244 | 42.40% |
| Linear | 0.5041 | ₹8,882 | ₹12,541 | 42.05% |
| Ridge | 0.4119 | ₹8,476 | ₹13,657 | 37.50% |
| Lasso | 0.4074 | ₹8,565 | ₹13,709 | 37.88% |
| Decision Tree | 0.3738 | ₹7,082 | ₹14,092 | 25.30% |
| Random Forest | 0.8751 | ₹4,385 | ₹6,293 | 17.57% |
| Extra Trees | 0.6403 | ₹5,755 | ₹10,681 | 21.65% |
| Gradient Boosting | 0.7311 | ₹5,413 | ₹9,235 | 18.79% |
| HistGradientBoosting | 0.8711 | ₹4,046 | ₹6,394 | 18.59% |
| XGBoost | 0.7636 | ₹5,143 | ₹8,659 | 18.85% |
| CatBoost | 0.7363 | ₹5,206 | ₹9,145 | 18.88% |

## 22. Baseline versus Final Model
The original legacy Random Forest was reported with R² 0.7671 and RMSE ₹10,194 under the original dataset split. The new Random Forest achieved R² 0.8751 and RMSE ₹6,292.60 using the audited grouped holdout and leakage-safe features.

## 23. Selected Model
Random Forest was selected by held-out RMSE and R². It had the best held-out R² and lower residual error than the other candidates.

## 24. Prediction Methodology
The model returns a real pipeline prediction. The range uses a training-only absolute-error quantile with a ₹10,119.53 radius and 90.09% measured coverage on the final test partition.

## 25. Backend Architecture
FastAPI exposes REST endpoints, Pydantic validates requests and SQLAlchemy persists predictions.

## 26. Frontend Architecture
The React frontend contains stateful pages for home, prediction, analytics, comparison, insights, history and about.

## 27. Database Design
The `predictions` table stores specifications, predicted price, range, segment, model metadata and UTC creation time.

## 28. API Endpoints
The application implements the health, summary, feature, brand, prediction, compare, analytics, model, history and export endpoints listed in the README.

## 29. UI/UX
The interface uses a dark premium design, responsive cards, light/dark themes, Recharts, Lucide icons and Framer Motion.

## 30. Screenshots
See [docs/screenshots](docs/screenshots/), covering desktop home, prediction form/result, history, comparison, analytics, model insights, mobile and light mode.

## 31. Functional Testing
Backend health, summary, features, brands, prediction, invalid payload, compare, history/export and model metrics were verified.

## 32. Automated Testing
- Backend: 13 tests passed after browser-session history isolation
- Frontend: 5 Vitest tests passed
- Playwright: 2 workflows passed
- Production frontend build: passed

## 33. Browser Verification
Playwright verified desktop 1440×900, laptop 1280×720, tablet 768×1024 and mobile 390×844. Dark and light themes, primary navigation, prediction, history, comparison, analytics, insights and theme switching were exercised.

The latest non-Docker verification served the built frontend through FastAPI and visited all seven pages. Prediction, history, comparison, analytics, model insights, theme toggle and a 390×844 viewport passed with 12 API calls, no API failures and no console errors.

## 34. Production Build
The Vite production build completed successfully. Route/chart dependencies were split, reducing the index bundle from 863.33 kB to 239.44 kB.

## 35. Bugs Resolved
The module collision in the database package, sparse/dense HistGradientBoosting preprocessing, Windows Unicode output, frontend unused imports, Vitest environment and Playwright strict locator issues were resolved.

## 36. Security
No secrets are stored in source. CORS is configurable, request values are validated, database operations are parameterized and API errors avoid stack traces. Prediction history is isolated by a server-signed HttpOnly browser cookie; this is anonymous browser-session isolation, not account authentication.

## 37. Folder Structure

```text
backend/app/       FastAPI application
backend/ml/        Audit and training
backend/artifacts/ Model and dataset artifacts
backend/tests/     Pytest suite
frontend/src/      React application
frontend/tests/    Playwright workflow
docs/screenshots/  Browser evidence
data/             Raw dataset
outputs/          Legacy EDA outputs
```

## 38. Installation
PowerShell commands are provided in README.md.

## 39. Deployment
Docker Compose configuration is included for local frontend/backend deployment. Docker runtime and public cloud deployment have not been verified. As of 2026-12-17, no public service or URL exists; GitHub/Render access and redistribution clearance remain blockers. See [DEPLOYMENT_REPORT.md](DEPLOYMENT_REPORT.md).

## 40. Known Limitations
The cleaned sample is small, processor families are broad, and prediction ranges are uncertainty estimates rather than guarantees. Demand, promotions and launch timing are not represented. The upstream repository has no published license metadata. The user reports having written permission/licensing for source, dataset, and model covering publication and hosting; the documents were not independently reviewed.

## 41. Future Enhancements
Add hyperparameter tuning, richer processor embeddings, launch-year features, account authentication, pagination and CI/CD.

## 42. Conclusion
MobiPrice AI's application and regression tests are verified, but Docker runtime and cloud deployment remain pending. GitHub authorization, Render access, and redistribution clearance must be completed before publishing. It should be used as a market-estimation aid rather than a formal valuation.

## 43. References
- Repository: https://github.com/Sreedakm/flipkart_smartphone_eda.git
- FastAPI, React, Vite and Scikit-learn project documentation
- Dataset source described by the repository as Kaggle Flipkart Mobiles 2026
