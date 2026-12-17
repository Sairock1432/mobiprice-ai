from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def valid_spec():
    return {
        "brand": "Samsung",
        "ram": 8,
        "rom": 256,
        "battery": 5000,
        "display_inch": 6.7,
        "rear_camera": 50,
        "front_camera": 12,
        "processor_family": "Snapdragon",
    }


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_dataset_summary():
    response = client.get("/api/dataset/summary")
    assert response.status_code == 200
    assert response.json()["raw_records"] == 33600


def test_feature_schema_and_brands():
    features = client.get("/api/features").json()
    brands = client.get("/api/brands").json()
    assert "ram" in features
    assert "Samsung" in brands["brands"]


def test_real_prediction():
    response = client.post("/api/predict", json=valid_spec())
    assert response.status_code == 200
    body = response.json()
    assert body["estimated_price"] > 1000
    assert body["price_low"] < body["estimated_price"] < body["price_high"]
    assert body["model_name"] == "Random Forest"


def test_invalid_prediction():
    spec = valid_spec()
    spec["ram"] = -1
    response = client.post("/api/predict", json=spec)
    assert response.status_code == 422


def test_unsupported_brand():
    spec = valid_spec()
    spec["brand"] = "Unknown Brand"
    response = client.post("/api/predict", json=spec)
    assert response.status_code == 422


def test_compare():
    second = valid_spec()
    second["brand"] = "Oneplus"
    second["ram"] = 12
    response = client.post("/api/compare", json={"smartphones": [valid_spec(), second]})
    assert response.status_code == 200
    assert len(response.json()["comparison"]) == 2


def test_history_persists_and_exports():
    created = client.post("/api/predict", json=valid_spec())
    prediction_id = created.json()["id"]
    detail = client.get(f"/api/predictions/history/{prediction_id}")
    assert detail.status_code == 200

    export = client.get("/api/predictions/export")
    assert export.status_code == 200
    assert "text/csv" in export.headers["content-type"]


def test_model_metrics():
    response = client.get("/api/models/metrics")
    assert response.status_code == 200
    assert response.json()["selected_model"] == "Random Forest"
    assert response.json()["metrics"]["r2"] > 0


def test_filtered_analytics_is_finite():
    response = client.get(
        "/api/analytics",
        params={"brand": "Samsung", "price_min": 10000, "price_max": 50000},
    )
    assert response.status_code == 200
    body = response.text
    assert "NaN" not in body


def test_missing_required_feature():
    spec = valid_spec()
    del spec["ram"]
    response = client.post("/api/predict", json=spec)
    assert response.status_code == 422


def test_history_sort_and_delete():
    created = client.post("/api/predict", json=valid_spec())
    prediction_id = created.json()["id"]
    response = client.get("/api/predictions/history", params={"sort": "highest"})
    assert response.status_code == 200
    delete = client.delete(f"/api/predictions/history/{prediction_id}")
    assert delete.status_code == 200


def test_history_isolation_ignores_spoofed_owner_header():
    visitor = TestClient(app)
    other_visitor = TestClient(app)
    created = visitor.post(
        "/api/predict",
        json=valid_spec(),
        headers={"X-Owner-ID": "attacker-selected-owner"},
    )
    assert created.status_code == 200
    prediction_id = created.json()["id"]
    cookie = visitor.cookies.get("mobiprice_session")
    assert cookie
    assert "httponly" in created.headers["set-cookie"].lower()

    forged_cookie = cookie[:-1] + ("0" if cookie[-1] != "0" else "1")
    other_visitor.cookies.set("mobiprice_session", forged_cookie)
    other_history = other_visitor.get(
        "/api/predictions/history",
        headers={"X-Owner-ID": "attacker-selected-owner"},
    )
    assert other_history.status_code == 200
    assert all(row["id"] != prediction_id for row in other_history.json()["predictions"])
    assert other_visitor.get(
        f"/api/predictions/history/{prediction_id}",
        headers={"X-Owner-ID": "attacker-selected-owner"},
    ).status_code == 404
    assert other_visitor.delete(
        f"/api/predictions/history/{prediction_id}",
        headers={"X-Owner-ID": "attacker-selected-owner"},
    ).status_code == 404
    assert other_visitor.delete(
        "/api/predictions/history",
        headers={"X-Owner-ID": "attacker-selected-owner"},
    ).json()["deleted"] == 0

    owner_history = visitor.get("/api/predictions/history")
    assert any(row["id"] == prediction_id for row in owner_history.json()["predictions"])
