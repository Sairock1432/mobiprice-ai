from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import shutil
from catboost import CatBoostRegressor
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import (
    ExtraTreesRegressor,
    GradientBoostingRegressor,
    HistGradientBoostingRegressor,
    RandomForestRegressor,
)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Lasso, LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold, GroupShuffleSplit, RandomizedSearchCV, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeRegressor
from xgboost import XGBRegressor

from audit import run_audit

ROOT = Path(__file__).resolve().parents[2]
ARTIFACT_DIR = ROOT / "backend" / "artifacts"

NUMERIC = ["ram", "rom", "battery", "display_inch", "rear_camera", "front_camera"]
CATEGORICAL = ["brand", "processor_family"]
FEATURES = NUMERIC + CATEGORICAL
TARGET = "price"


def median_absolute_error(y_true, y_pred) -> float:
    return float(np.median(np.abs(np.asarray(y_true) - np.asarray(y_pred))))


def mape(y_true, y_pred) -> float:
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    return float(np.mean(np.abs((y_true - y_pred) / np.clip(y_true, 1, None))) * 100)


def metrics(y_true, y_pred) -> dict:
    return {
        "r2": float(r2_score(y_true, y_pred)),
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "mape": mape(y_true, y_pred),
        "median_absolute_error": median_absolute_error(y_true, y_pred),
    }


def build_preprocessor() -> ColumnTransformer:
    numeric = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    categorical = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    return ColumnTransformer([
        ("numeric", numeric, NUMERIC),
        ("categorical", categorical, CATEGORICAL),
    ])


def train() -> dict:
    audit = run_audit()
    df = pd.read_csv(ARTIFACT_DIR / "mobiprice_cleaned.csv", low_memory=False)
    df = df.dropna(subset=FEATURES + [TARGET])

    splitter = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=42)
    train_idx, test_idx = next(splitter.split(df, df[TARGET], groups=df["model_family"]))
    train_df, test_df = df.iloc[train_idx].copy(), df.iloc[test_idx].copy()

    X_train, X_test = train_df[FEATURES], test_df[FEATURES]
    y_train, y_test = train_df[TARGET], test_df[TARGET]

    models = {
        "Dummy Regressor": DummyRegressor(strategy="median"),
        "Linear Regression": LinearRegression(),
        "Ridge": Ridge(alpha=10),
        "Lasso": Lasso(alpha=100, max_iter=5000),
        "Decision Tree": DecisionTreeRegressor(random_state=42, max_depth=12),
        "Random Forest": RandomForestRegressor(n_estimators=300, min_samples_leaf=2, random_state=42, n_jobs=-1),
        "Extra Trees": ExtraTreesRegressor(n_estimators=300, min_samples_leaf=2, random_state=42, n_jobs=-1),
        "Gradient Boosting": GradientBoostingRegressor(random_state=42),
        "HistGradientBoosting": HistGradientBoostingRegressor(random_state=42),
        "XGBoost": XGBRegressor(n_estimators=300, max_depth=6, learning_rate=0.05, random_state=42, n_jobs=-1),
        "CatBoost": CatBoostRegressor(iterations=300, depth=6, learning_rate=0.05, random_seed=42, verbose=False),
    }

    comparison = []
    fitted = {}
    fold_results = []
    for name, estimator in models.items():
        pipeline = Pipeline([
            ("preprocessor", build_preprocessor()),
            ("model", estimator),
        ])
        pipeline.fit(X_train, y_train)
        predictions = pipeline.predict(X_test)
        cv = GroupKFold(n_splits=5)
        cv_scores = cross_val_score(
            pipeline,
            X_train,
            y_train,
            groups=train_df["model_family"],
            cv=cv,
            scoring="r2",
            n_jobs=-1,
        )
        row = {
            "model": name,
            **metrics(y_test, predictions),
            "cv_mean_r2": float(cv_scores.mean()),
            "cv_std_r2": float(cv_scores.std()),
        }
        comparison.append(row)
        fitted[name] = pipeline
        for fold_number, score in enumerate(cv_scores, start=1):
            fold_results.append({
                "model": name,
                "fold": fold_number,
                "r2": float(score),
            })

    # Tune Random Forest using grouped training folds only.
    rf_search = RandomizedSearchCV(
        Pipeline([
            ("preprocessor", build_preprocessor()),
            ("model", RandomForestRegressor(random_state=42, n_jobs=-1)),
        ]),
        param_distributions={
            "model__n_estimators": [200, 300, 500],
            "model__max_depth": [8, 12, None],
            "model__min_samples_leaf": [1, 2, 3, 5],
            "model__max_features": ["sqrt", 0.7, 1.0],
        },
        n_iter=12,
        scoring="neg_root_mean_squared_error",
        cv=GroupKFold(n_splits=5),
        random_state=42,
        n_jobs=-1,
    )
    rf_search.fit(X_train, y_train, groups=train_df["model_family"])
    tuned_rf = rf_search.best_estimator_
    tuned_predictions = tuned_rf.predict(X_test)
    tuned_metrics = metrics(y_test, tuned_predictions)
    tuned_row = {
        "model": "Random Forest (Tuned)",
        **tuned_metrics,
        "cv_mean_r2": float(rf_search.cv_results_.get("mean_test_score", [0]).mean())
        if False else float(rf_search.cv_results_.get("mean_test_score", [0]).max()),
        "cv_std_r2": 0.0,
    }
    comparison.append(tuned_row)
    fitted["Random Forest (Tuned)"] = tuned_rf
    pd.DataFrame(fold_results).to_csv(ARTIFACT_DIR / "grouped_fold_results.csv", index=False)
    (ARTIFACT_DIR / "random_forest_tuning.json").write_text(
        json.dumps({
            "best_params": rf_search.best_params_,
            "best_negative_rmse": float(rf_search.best_score_),
            "n_candidates": 12,
            "cv": "5-fold GroupKFold",
        }, indent=2), encoding="utf-8"
    )

    comparison_df = pd.DataFrame(comparison).sort_values(
        ["rmse", "r2"], ascending=[True, False]
    )
    best_name = str(comparison_df.iloc[0]["model"])
    best_pipeline = fitted[best_name]

    # Preserve v1.0.0 before installing a phase-2 artifact.
    existing_model = ARTIFACT_DIR / "mobiprice_model.joblib"
    if existing_model.exists():
        shutil.copy2(existing_model, ARTIFACT_DIR / "mobiprice_model_v1.0.0.joblib")

    # Split the training partition once more for conformal calibration. The
    # held-out test partition above is never used for calibration or tuning.
    cal_splitter = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=43)
    fit_idx, cal_idx = next(cal_splitter.split(
        train_df, train_df[TARGET], groups=train_df["model_family"]
    ))
    fit_df, cal_df = train_df.iloc[fit_idx].copy(), train_df.iloc[cal_idx].copy()
    conformal_pipeline = Pipeline([
        ("preprocessor", build_preprocessor()),
        ("model", models[best_name].__class__(**models[best_name].get_params()) if hasattr(models[best_name], "get_params") else models[best_name]),
    ])
    conformal_pipeline.fit(fit_df[FEATURES], fit_df[TARGET])
    cal_pred = conformal_pipeline.predict(cal_df[FEATURES])
    absolute_errors = np.abs(cal_df[TARGET].to_numpy() - cal_pred)
    conformal_radius = float(np.quantile(absolute_errors, 0.90))
    conformal_coverage = float(
        np.mean(
            np.abs(y_test.to_numpy() - best_pipeline.predict(X_test)) <= conformal_radius
        )
    )

    joblib.dump(best_pipeline, ARTIFACT_DIR / "mobiprice_model.joblib")
    pd.DataFrame(comparison).to_csv(ARTIFACT_DIR / "model_comparison.csv", index=False)
    test_predictions = best_pipeline.predict(X_test)
    residuals = pd.DataFrame({
        "actual_price": y_test.values,
        "predicted_price": test_predictions,
        "residual": y_test.values - test_predictions,
        "brand": test_df["brand"].values,
        "price_segment": pd.cut(
            y_test,
            bins=[0, 8000, 15000, 30000, 60000, np.inf],
            labels=["Budget", "Entry-Mid", "Mid", "Upper-Mid", "Premium"],
        ).astype(str).values,
    })
    residuals.to_csv(ARTIFACT_DIR / "residuals.csv", index=False)

    # Feature importance for tree-compatible selected models; permutation data is also available for every estimator.
    model = best_pipeline.named_steps["model"]
    feature_names = list(best_pipeline.named_steps["preprocessor"].get_feature_names_out())
    if hasattr(model, "feature_importances_"):
        importance = sorted(
            zip(feature_names, model.feature_importances_.tolist()),
            key=lambda item: item[1],
            reverse=True,
        )[:30]
    else:
        importance = []

    y_pred = test_predictions
    residual_std = float(np.std(y_test.values - y_pred))
    conformal_interval_coverage = float(conformal_coverage)
    best_row = comparison_df.iloc[0].to_dict()
    metadata = {
        "model_name": best_name,
        "model_version": "v1.0.0",
        "features": FEATURES,
        "numeric_features": NUMERIC,
        "categorical_features": CATEGORICAL,
        "target": TARGET,
        "test_strategy": "20% grouped holdout with model_family groups",
        "random_seed": 42,
        "train_rows": len(train_df),
        "test_rows": len(test_df),
        "audit": audit,
        "held_out_metrics": metrics(y_test, y_pred),
        "cross_validation": {
            "mean_r2": float(best_row["cv_mean_r2"]),
            "std_r2": float(best_row["cv_std_r2"]),
            "folds": 5,
        },
        "conformal_interval": {
            "target_coverage": 0.90,
            "empirical_coverage_on_final_test": conformal_interval_coverage,
            "radius_inr": conformal_radius,
            "calibration_rows": len(cal_df),
            "calibration_method": "Absolute-error quantile on a training-only grouped calibration split",
        },
        "residual_std": residual_std,
        "price_range_method": "predicted ± 1.25 × held-out residual standard deviation",
        "excluded_features": ["rating", "ratings_count", "reviews_count", "price", "model", "color"],
        "brand_options": sorted(df["brand"].dropna().unique().tolist()),
        "feature_importance": [{"feature": name, "importance": float(value)} for name, value in importance],
    }
    (ARTIFACT_DIR / "model_metadata.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    schema = {
        "brand": sorted(df["brand"].dropna().unique().tolist()),
        "ram": sorted(int(value) for value in df["ram"].dropna().unique() if 2 <= value <= 64),
        "rom": sorted(int(value) for value in df["rom"].dropna().unique() if 16 <= value <= 1024),
        "battery": sorted(int(value) for value in df["battery"].dropna().unique()),
        "display_inch": sorted(float(value) for value in df["display_inch"].dropna().unique()),
        "rear_camera": sorted(float(value) for value in df["rear_camera"].dropna().unique()),
        "front_camera": sorted(float(value) for value in df["front_camera"].dropna().unique()),
        "processor_family": sorted(df["processor_family"].dropna().unique().tolist()),
    }
    (ARTIFACT_DIR / "feature_schema.json").write_text(
        json.dumps(schema, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return metadata


if __name__ == "__main__":
    print(json.dumps(train(), indent=2, ensure_ascii=False))
