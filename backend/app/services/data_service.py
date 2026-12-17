from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
ARTIFACT_DIR = ROOT / "backend" / "artifacts"


class DataService:
    def __init__(self):
        self.cleaned = pd.read_csv(ARTIFACT_DIR / "mobiprice_cleaned.csv", low_memory=False)
        self.raw_path = next(
            (
                path
                for path in (
                    ROOT / "data" / "flipkart_mobiles_dataset_2026.csv",
                    ROOT / "data" / "flipkart_mobiles_2026.csv",
                )
                if path.exists()
            ),
            None,
        )
        self.raw = pd.read_csv(self.raw_path, low_memory=False) if self.raw_path else pd.DataFrame()
        self.schema = json.loads((ARTIFACT_DIR / "feature_schema.json").read_text(encoding="utf-8"))
        self.metadata = json.loads((ARTIFACT_DIR / "model_metadata.json").read_text(encoding="utf-8"))

    def summary(self) -> dict:
        prices = self.cleaned["price"]
        return {
            "raw_records": len(self.raw) if not self.raw.empty else self.metadata["audit"]["raw_records"],
            "cleaned_records": len(self.cleaned),
            "brands": int(self.cleaned["brand"].nunique()),
            "average_price": float(prices.mean()),
            "median_price": float(prices.median()),
            "minimum_price": float(prices.min()),
            "maximum_price": float(prices.max()),
        }

    def analytics(self, brand: str = "All", price_min: float | None = None, price_max: float | None = None) -> dict:
        df = self.cleaned
        if brand and brand != "All":
            df = df[df["brand"].str.lower() == brand.lower()].copy()
        if price_min is not None:
            df = df[df["price"] >= price_min]
        if price_max is not None:
            df = df[df["price"] <= price_max]
        brand_prices = (
            df.groupby("brand", as_index=False)["price"].agg(["count", "mean", "median"])
            .reset_index()
            .sort_values("median", ascending=False)
        )
        segments = pd.cut(
            df["price"],
            bins=[0, 8000, 15000, 30000, 60000, float("inf")],
            labels=["Budget", "Entry-Mid", "Mid", "Upper-Mid", "Premium"],
        ).value_counts().sort_index()

        correlation_columns = [
            column for column in
            ["price", "ram", "rom", "battery", "display_inch", "rear_camera", "front_camera", "rating"]
            if column in df.columns
        ]
        numeric = df[correlation_columns].corr().fillna(0).replace([float("inf"), float("-inf")], 0).round(4)
        price_counts = df["price"].value_counts(bins=18).sort_index()
        return {
            "price_distribution": [
                {"range": str(interval), "min": float(interval.left), "max": float(interval.right), "count": int(count)}
                for interval, count in price_counts.items()
            ],
            "brand_summary": [
                {"brand": row["brand"], "count": int(row["count"]), "mean": round(float(row["mean"]), 2), "median": round(float(row["median"]), 2)}
                for _, row in brand_prices.iterrows()
            ],
            "ram_vs_price": [
                {"ram": float(row["ram"]), "price": float(row["price"])}
                for _, row in df[["ram", "price"]].dropna().iterrows()
            ],
            "storage_vs_price": [
                {"rom": float(row["rom"]), "price": float(row["price"])}
                for _, row in df[["rom", "price"]].dropna().iterrows()
            ],
            "camera_vs_price": [
                {"rear_camera": float(row["rear_camera"]), "price": float(row["price"])}
                for _, row in df[["rear_camera", "price"]].dropna().iterrows()
            ],
            "battery_vs_price": [
                {"battery": float(row["battery"]), "price": float(row["price"])}
                for _, row in df[["battery", "price"]].dropna().iterrows()
            ],
            "rating_distribution": [
                {"rating": float(row), "count": int(count)}
                for row, count in df["rating"].round(1).value_counts().sort_index().items()
            ] if "rating" in df else [],
            "segments": [{"segment": str(index), "count": int(count)} for index, count in segments.items()],
            "charm_pricing": [
                {"name": "Charm-priced", "value": int(df["price"].astype(int).mod(1000).isin([99, 199, 299, 399, 499, 599, 699, 799, 899, 999]).sum())},
                {"name": "Standard", "value": int(len(df) - df["price"].astype(int).mod(1000).isin([99, 199, 299, 399, 499, 599, 699, 799, 899, 999]).sum())},
            ],
            "correlation": [
                {"feature": feature, **{other: float(numeric.loc[feature, other]) for other in numeric.columns}}
                for feature in numeric.index
            ],
        }
