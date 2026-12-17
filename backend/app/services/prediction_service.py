from __future__ import annotations

from datetime import datetime, timezone
import json

import joblib
import pandas as pd
from pathlib import Path

from app.schemas.prediction import SmartphoneSpec


ROOT = Path(__file__).resolve().parents[3]
ARTIFACT_DIR = ROOT / "backend" / "artifacts"


class PredictionService:
    def __init__(self):
        self.model = joblib.load(ARTIFACT_DIR / "mobiprice_model.joblib")
        self.metadata = json.loads((ARTIFACT_DIR / "model_metadata.json").read_text(encoding="utf-8"))
        self.schema = json.loads((ARTIFACT_DIR / "feature_schema.json").read_text(encoding="utf-8"))
        self.cleaned = pd.read_csv(ARTIFACT_DIR / "mobiprice_cleaned.csv", low_memory=False)

    def predict(self, spec: SmartphoneSpec) -> dict:
        frame = pd.DataFrame([{
            "ram": spec.ram,
            "rom": spec.rom,
            "battery": spec.battery,
            "display_inch": spec.display_inch,
            "rear_camera": spec.rear_camera,
            "front_camera": spec.front_camera,
            "brand": spec.brand,
            "processor_family": spec.processor_family,
        }])
        estimate = float(max(1000, round(float(self.model.predict(frame)[0]), 2)))
        conformal = self.metadata.get("conformal_interval", {})
        margin = float(conformal.get("radius_inr", 1.25 * float(self.metadata["residual_std"])))
        low = max(1000, round(estimate - margin, 2))
        high = round(estimate + margin, 2)

        if estimate < 8000:
            segment = "Budget"
        elif estimate < 15000:
            segment = "Entry-Mid"
        elif estimate < 30000:
            segment = "Mid"
        elif estimate < 60000:
            segment = "Upper-Mid"
        else:
            segment = "Premium"

        similar = self.cleaned[
            (self.cleaned["brand"].str.lower() == spec.brand.lower())
            | (
                (self.cleaned["ram"].sub(spec.ram).abs() <= 2)
                & (self.cleaned["rom"].sub(spec.rom).abs() <= 64)
            )
        ].copy()
        similar["distance"] = (
            (similar["ram"] - spec.ram).abs() / 8
            + (similar["rom"] - spec.rom).abs() / 128
            + (similar["battery"] - spec.battery).abs() / 1000
        )
        similar = similar.nsmallest(5, "distance")

        warning = None
        if spec.brand not in self.schema["brand"]:
            warning = "This brand was not represented in the training dataset."
        elif spec.processor_family not in self.schema["processor_family"]:
            warning = "This processor family was not represented in the training dataset."
        else:
            numeric = {
                "ram": spec.ram,
                "rom": spec.rom,
                "battery": spec.battery,
                "display_inch": spec.display_inch,
                "rear_camera": spec.rear_camera,
                "front_camera": spec.front_camera,
            }
            outside = []
            for name, value in numeric.items():
                values = self.cleaned[name].dropna().astype(float)
                if value < float(values.quantile(0.01)) or value > float(values.quantile(0.99)):
                    outside.append(name)
            if outside:
                warning = "Out-of-distribution configuration: " + ", ".join(outside) + ". Use the estimate cautiously."

        factors = [
            {"name": item["feature"].replace("numeric__", "").replace("categorical__", ""), "importance": item["importance"]}
            for item in self.metadata["feature_importance"][:8]
        ]
        return {
            "estimated_price": estimate,
            "price_low": low,
            "price_high": high,
            "price_segment": segment,
            "specifications": spec,
            "factors": factors,
            "similar_smartphones": [
                {
                    "model": str(row.get("model", "Unknown")),
                    "brand": str(row["brand"]),
                    "price": float(row["price"]),
                    "ram": float(row["ram"]),
                    "rom": float(row["rom"]),
                    "battery": float(row["battery"]),
                    "display_inch": float(row["display_inch"]),
                }
                for _, row in similar.iterrows()
            ],
            "model_name": self.metadata["model_name"],
            "model_version": self.metadata["model_version"],
            "timestamp": datetime.now(timezone.utc),
            "warning": warning,
        }
