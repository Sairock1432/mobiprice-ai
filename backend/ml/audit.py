from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "backend" / "artifacts"


def find_dataset() -> Path:
    candidates = [
        DATA_DIR / "flipkart_mobiles_dataset_2026.csv",
        DATA_DIR / "flipkart_mobiles_2026.csv",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise FileNotFoundError("Flipkart smartphone dataset was not found in data/")


def numeric_camera(value: object) -> float:
    match = re.search(r"([0-9]+(?:\.[0-9]+)?)", str(value))
    return float(match.group(1)) if match else 0.0


def normalize_model_family(model: object) -> str:
    text = str(model).upper()
    text = re.sub(r"\([^)]*\)", " ", text)
    text = re.sub(r"\b\d{2,4}\s*(GB|TB)\b", " ", text, flags=re.I)
    text = re.sub(r"\b(5G|4G|LTE)\b", " ", text, flags=re.I)
    text = re.sub(r"\b(BLUE|BLACK|WHITE|GREEN|RED|VIOLET|GREY|GRAY|SILVER|GOLD|PURPLE|ORANGE|PINK|YELLOW|TITANIUM|BEIGE|MINT|CYAN)\b", " ", text)
    text = re.sub(r"[^A-Z0-9]+", " ", text).strip()
    return re.sub(r"\s+", " ", text)


def processor_family(value: object) -> str:
    text = str(value).strip()
    upper = text.upper()
    rules = (
        ("SNAPDRAGON", "Snapdragon"),
        ("DIMENSITY", "Dimensity"),
        ("EXYNOS", "Exynos"),
        ("HELIOS", "Helio"),
        ("HELIO", "Helio"),
        ("MEDIATEK", "Mediatek"),
        ("TENSOR", "Tensor"),
        ("BIONIC", "Bionic"),
        ("UNICOM", "Unicom"),
        ("SPREADTRUM", "Spreadtrum"),
    )
    for needle, family in rules:
        if needle in upper:
            return family
    return "Other"


def clean_dataset(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    raw_rows = len(df)
    work = df.copy()
    work.columns = [str(column).strip().lower().replace("-", "_").replace(" ", "_") for column in work.columns]

    work["brand"] = work["brand"].astype(str).str.strip().str.title()
    work["price"] = pd.to_numeric(work["price"], errors="coerce")
    for column in ("rating", "ratings_count", "reviews_count", "ram", "rom", "battery", "display_inch"):
        work[column] = pd.to_numeric(work[column], errors="coerce")
    work["rear_camera"] = work["rear_camera"].map(numeric_camera)
    work["front_camera"] = work["front_camera"].map(numeric_camera)
    work["processor_family"] = work["processor"].map(processor_family)
    work["model_family"] = work["model"].map(normalize_model_family)

    missing_before = int(work.isna().sum().sum())
    invalid_price_pre_variant = int((~work["price"].between(1000, 300000)).sum())
    invalid_price = int((~work["price"].between(1000, 300000)).sum())
    work_valid_price = work[work["price"].between(1000, 300000)].copy()

    plausibility = (
        work_valid_price["ram"].between(2, 64)
        & work_valid_price["rom"].between(16, 1024)
        & work_valid_price["battery"].between(1000, 10000)
        & work_valid_price["display_inch"].between(3.0, 8.0)
    )
    invalid_specs = int((~plausibility).sum())
    work = work_valid_price[plausibility].copy()

    exact_duplicates_raw = int(df.duplicated().sum())
    work_valid_price_no_duplicates = work_valid_price.drop_duplicates().copy()
    exact_duplicates = int(len(work_valid_price) - len(work_valid_price_no_duplicates))
    work_valid_price = work_valid_price_no_duplicates
    variant_columns = [
        "model", "brand", "ram", "rom", "battery", "display_inch",
        "rear_camera", "front_camera", "processor", "price",
    ]
    spec_duplicates = int(work.duplicated(subset=variant_columns).sum())
    work_before_variant_deduplication = work.copy()
    work = work.drop_duplicates(subset=variant_columns, keep="first")
    raw_variant_columns = [
        "model", "brand", "ram", "rom", "battery", "display_inch",
        "rear_camera", "front_camera", "processor", "price",
    ]
    specification_variants_raw = len(
        df.drop_duplicates(subset=raw_variant_columns, keep="first")
    )
    specification_variants = len(work_before_variant_deduplication.drop_duplicates(subset=variant_columns, keep="first"))
    valid_price_before_plausibility = work_valid_price.copy()
    specification_variants_pre_plausibility = len(
        valid_price_before_plausibility.drop_duplicates(subset=variant_columns, keep="first")
    )

    sequential = df.copy()
    sequential["brand"] = sequential["brand"].astype(str).str.strip().str.title()
    sequential["price"] = pd.to_numeric(sequential["price"], errors="coerce")
    stage_1 = int((~sequential["price"].between(1000, 300000)).sum())
    sequential = sequential[sequential["price"].between(1000, 300000)].copy()
    stage_2 = int(sequential.duplicated().sum())
    sequential = sequential.drop_duplicates().copy()
    for column in ("ram", "rom", "battery", "display_inch"):
        sequential[column] = pd.to_numeric(sequential[column], errors="coerce")
    plausible = (
        sequential["ram"].between(2, 64)
        & sequential["rom"].between(16, 1024)
        & sequential["battery"].between(1000, 10000)
        & sequential["display_inch"].between(3.0, 8.0)
    )
    stage_3 = int((~plausible).sum())
    sequential = sequential[plausible].copy()
    stage_4 = int(sequential.duplicated(subset=variant_columns).sum())
    sequential = sequential.drop_duplicates(subset=variant_columns, keep="first")

    audit = {
        "raw_records": raw_rows,
        "cleaned_records": len(work),
        "removed_exact_duplicates": exact_duplicates_raw,
        "removed_exact_duplicates_after_price_filter": exact_duplicates,
        "removed_specification_duplicates": spec_duplicates,
        "removed_invalid_price": invalid_price,
        "removed_invalid_specs": invalid_specs,
        "missing_values_before_parsing": missing_before,
        "brands": int(work["brand"].nunique()),
        "raw_brands": int(df["brand"].nunique()),
        "specification_variants_before_invalid_filters": specification_variants,
        "specification_variants_pre_plausibility": specification_variants_pre_plausibility,
        "specification_variants_raw": specification_variants_raw,
        "sequential_cleaning": {
            "stage_1_invalid_price_records": stage_1,
            "stage_2_exact_duplicate_records": stage_2,
            "stage_3_implausible_specification_records": stage_3,
            "stage_4_specification_duplicate_records": stage_4,
            "final_cleaned_records": len(sequential),
            "brand_count_raw_exact": int(df["brand"].nunique()),
            "brand_count_raw_normalized": int(df["brand"].astype(str).str.strip().str.title().nunique()),
            "brand_count_final": int(work["brand"].nunique()),
            "sequential_removed_total": int(stage_1 + stage_2 + stage_3 + stage_4),
            "legitimate_recovery": "None; repeated listings and implausible specifications are not restored.",
        },
        "additional_records_removed_after_variant_deduplication": len(work_before_variant_deduplication) - specification_variants,
        "removed_invalid_price_pre_variant_deduplication": invalid_price_pre_variant,
        "final_columns": len(work.columns),
    }
    return work.reset_index(drop=True), audit


def run_audit() -> dict:
    path = find_dataset()
    raw = pd.read_csv(path, low_memory=False)
    clean, audit = clean_dataset(raw)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    clean.to_csv(OUT_DIR / "mobiprice_cleaned.csv", index=False)
    audit["dataset_path"] = path.relative_to(ROOT).as_posix()
    audit["data_dictionary"] = {
        "brand": "Normalized smartphone brand",
        "ram": "RAM in GB",
        "rom": "Internal storage in GB",
        "battery": "Battery capacity in mAh",
        "display_inch": "Display size in inches",
        "rear_camera": "Normalized leading rear camera MP",
        "front_camera": "Normalized leading front camera MP",
        "processor": "Original processor text",
        "processor_family": "Derived processor family",
        "model_family": "Normalized model family for grouped splitting",
        "price": "Target market price in INR",
    }
    (OUT_DIR / "dataset_audit.json").write_text(
        json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return audit


if __name__ == "__main__":
    print(json.dumps(run_audit(), indent=2, ensure_ascii=False))
