from __future__ import annotations

import csv
import io
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app.core.config import CORS_ORIGINS
from app.core.session import sign_owner_id, verify_owner_cookie
from app.database import get_db
from app.models import Base, Prediction
from app.database import engine
from app.schemas.prediction import CompareRequest, PredictionResponse, SmartphoneSpec
from app.services.data_service import DataService
from app.services.prediction_service import PredictionService


ROOT = Path(__file__).resolve().parents[2]
ARTIFACT_DIR = ROOT / "backend" / "artifacts"

app = FastAPI(
    title="MobiPrice AI API",
    version="1.1.0",
    description="Real smartphone price prediction and market analytics API",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def browser_session(request: Request, call_next):
    owner_id = verify_owner_cookie(request.cookies.get("mobiprice_session"))
    issue_cookie = owner_id is None
    if issue_cookie:
        owner_id = uuid.uuid4().hex
    request.state.owner_id = owner_id

    response = await call_next(request)
    if issue_cookie:
        forwarded_proto = request.headers.get("x-forwarded-proto", "").split(",", 1)[0].strip()
        response.set_cookie(
            key="mobiprice_session",
            value=sign_owner_id(owner_id),
            max_age=31536000,
            httponly=True,
            secure=request.url.scheme == "https" or forwarded_proto == "https",
            samesite="lax",
            path="/",
        )
    return response


def get_owner_id(request: Request) -> str:
    return request.state.owner_id


Base.metadata.create_all(bind=engine)
with engine.begin() as connection:
    from sqlalchemy import inspect, text
    columns = {column["name"] for column in inspect(connection).get_columns("predictions")}
    if "owner_id" not in columns:
        connection.execute(text("ALTER TABLE predictions ADD COLUMN owner_id VARCHAR(36)"))
data_service = DataService()
prediction_service = PredictionService()


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    raise HTTPException(status_code=422, detail=str(exc))


@app.get("/api/health")
def health():
    return {"status": "ok", "model_loaded": True, "timestamp": datetime.now(timezone.utc).isoformat()}


@app.get("/api/dataset/summary")
def dataset_summary():
    return data_service.summary()


@app.get("/api/features")
def features():
    return prediction_service.schema


@app.get("/api/brands")
def brands():
    return {"brands": prediction_service.schema["brand"]}


@app.post("/api/predict", response_model=PredictionResponse)
def predict(spec: SmartphoneSpec, owner_id: str = Depends(get_owner_id), db: Session = Depends(get_db)):
    if spec.brand not in prediction_service.schema["brand"]:
        raise HTTPException(status_code=422, detail=f"Unsupported brand: {spec.brand}")
    if spec.processor_family not in prediction_service.schema["processor_family"]:
        raise HTTPException(status_code=422, detail=f"Unsupported processor family: {spec.processor_family}")
    result = prediction_service.predict(spec)
    row = Prediction(
        owner_id=owner_id,
        brand=spec.brand,
        ram=spec.ram,
        rom=spec.rom,
        battery=spec.battery,
        display_inch=spec.display_inch,
        rear_camera=spec.rear_camera,
        front_camera=spec.front_camera,
        processor_family=spec.processor_family,
        predicted_price=result["estimated_price"],
        price_low=result["price_low"],
        price_high=result["price_high"],
        price_segment=result["price_segment"],
        model_name=result["model_name"],
        model_version=result["model_version"],
        details_json=json.dumps(result, default=str),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    result["id"] = row.id
    return result


@app.post("/api/compare")
def compare(request: CompareRequest):
    results = []
    for spec in request.smartphones:
        if spec.brand not in prediction_service.schema["brand"]:
            raise HTTPException(status_code=422, detail=f"Unsupported brand: {spec.brand}")
        if spec.processor_family not in prediction_service.schema["processor_family"]:
            raise HTTPException(status_code=422, detail=f"Unsupported processor family: {spec.processor_family}")
        prediction = prediction_service.predict(spec)
        results.append({"specifications": spec.model_dump(), **prediction})
    return {"comparison": results}


@app.get("/api/analytics")
def analytics(brand: str = "All", price_min: float | None = None, price_max: float | None = None):
    return data_service.analytics(brand=brand, price_min=price_min, price_max=price_max)


@app.get("/api/models/metrics")
def model_metrics():
    import pandas as pd

    comparison = pd.read_csv(ARTIFACT_DIR / "model_comparison.csv").fillna(0)
    return {
        "selected_model": prediction_service.metadata["model_name"],
        "model_version": prediction_service.metadata["model_version"],
        "metrics": prediction_service.metadata["held_out_metrics"],
        "comparison": comparison.to_dict("records"),
        "train_rows": prediction_service.metadata["train_rows"],
        "test_rows": prediction_service.metadata["test_rows"],
        "test_strategy": prediction_service.metadata["test_strategy"],
        "random_seed": prediction_service.metadata["random_seed"],
        "conformal_interval": prediction_service.metadata.get("conformal_interval"),
    }


@app.get("/api/models/feature-importance")
def feature_importance():
    return {"features": prediction_service.metadata["feature_importance"]}


@app.get("/api/models/residuals")
def residuals():
    import pandas as pd

    frame = pd.read_csv(ARTIFACT_DIR / "residuals.csv")
    return {
        "points": frame.to_dict("records"),
        "price_segments": (
            frame.groupby("price_segment", as_index=False)
            .agg(actual_mean=("actual_price", "mean"), predicted_mean=("predicted_price", "mean"), mae=("residual", lambda values: values.abs().mean()))
            .fillna(0)
            .round(2)
            .to_dict("records")
        ),
    }


def prediction_to_dict(row: Prediction) -> dict:
    details = json.loads(row.details_json) if row.details_json else {}
    return {
        "id": row.id,
        "brand": row.brand,
        "ram": row.ram,
        "rom": row.rom,
        "battery": row.battery,
        "display_inch": row.display_inch,
        "rear_camera": row.rear_camera,
        "front_camera": row.front_camera,
        "processor_family": row.processor_family,
        "predicted_price": row.predicted_price,
        "price_low": row.price_low,
        "price_high": row.price_high,
        "price_segment": row.price_segment,
        "model_name": row.model_name,
        "model_version": row.model_version,
        "timestamp": row.created_at.isoformat(),
        "details": details,
    }


@app.get("/api/predictions/history")
def prediction_history(search: str = "", sort: str = "newest", owner_id: str = Depends(get_owner_id), db: Session = Depends(get_db)):
    query = db.query(Prediction)
    query = query.filter(Prediction.owner_id == owner_id)
    if search:
        query = query.filter(Prediction.brand.ilike(f"%{search}%"))
    if sort == "oldest":
        query = query.order_by(Prediction.created_at.asc())
    elif sort == "highest":
        query = query.order_by(Prediction.predicted_price.desc())
    elif sort == "lowest":
        query = query.order_by(Prediction.predicted_price.asc())
    else:
        query = query.order_by(Prediction.created_at.desc())
    return {"predictions": [prediction_to_dict(row) for row in query.all()]}


@app.get("/api/predictions/history/{prediction_id}")
def prediction_history_detail(prediction_id: int, owner_id: str = Depends(get_owner_id), db: Session = Depends(get_db)):
    row = db.query(Prediction).filter(Prediction.id == prediction_id, Prediction.owner_id == owner_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Prediction was not found")
    return prediction_to_dict(row)


@app.delete("/api/predictions/history/{prediction_id}")
def delete_prediction(prediction_id: int, owner_id: str = Depends(get_owner_id), db: Session = Depends(get_db)):
    row = db.query(Prediction).filter(Prediction.id == prediction_id, Prediction.owner_id == owner_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Prediction was not found")
    db.delete(row)
    db.commit()
    return {"deleted": prediction_id}


@app.delete("/api/predictions/history")
def clear_predictions(owner_id: str = Depends(get_owner_id), db: Session = Depends(get_db)):
    count = db.query(Prediction).filter(Prediction.owner_id == owner_id).delete()
    db.commit()
    return {"deleted": count}


@app.get("/api/predictions/export")
def export_predictions(owner_id: str = Depends(get_owner_id), db: Session = Depends(get_db)):
    rows = db.query(Prediction).filter(Prediction.owner_id == owner_id).order_by(Prediction.created_at.desc()).all()
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow([
        "id", "timestamp", "brand", "ram", "rom", "battery", "display_inch",
        "rear_camera", "front_camera", "processor_family", "predicted_price",
        "price_low", "price_high", "price_segment", "model_name", "model_version",
    ])
    for row in rows:
        writer.writerow([
            row.id, row.created_at.isoformat(), row.brand, row.ram, row.rom,
            row.battery, row.display_inch, row.rear_camera, row.front_camera,
            row.processor_family, row.predicted_price, row.price_low, row.price_high,
            row.price_segment, row.model_name, row.model_version,
        ])
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=mobiprice_prediction_history.csv"},
    )


FRONTEND_DIST = ROOT / "frontend" / "dist"
if FRONTEND_DIST.is_dir():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="frontend-assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def frontend_spa(full_path: str):
        file_path = FRONTEND_DIST / full_path
        if full_path and file_path.is_file():
            return FileResponse(file_path)
        return FileResponse(FRONTEND_DIST / "index.html")
