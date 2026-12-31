"""Integration and concurrency tests for FastAPI quota & guardrail endpoints."""

from __future__ import annotations

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db import init_db, reset_quota
from app.main import app


def test_concurrent_quota_consume_never_oversells(tmp_path: Path) -> None:
    test_db = tmp_path / "test_service.db"
    app.state.db_path = test_db
    init_db(db_path=test_db, default_quota=10)
    reset_quota(sku_id=1, remaining=10, db_path=test_db)

    with TestClient(app) as client:
        def send_consume(_: int) -> int:
            resp = client.post("/api/v1/quota/consume", json={"sku_id": 1})
            return resp.status_code

        with ThreadPoolExecutor(max_workers=20) as pool:
            statuses = list(pool.map(send_consume, range(30)))

        assert statuses.count(200) == 10
        assert statuses.count(409) == 20

        quota_resp = client.get("/api/v1/quota/1")
        assert quota_resp.status_code == 200
        assert quota_resp.json()["remaining"] == 0


def test_predict_triggers_safe_fallback_on_low_variance() -> None:
    with TestClient(app) as client:
        resp = client.post(
            "/predict",
            json={"rgb_mean_luminance": 0.5, "sample_scores": [0.9], "feature_variance": 0.01},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["optical_enabled"] is False
        assert body["execution_mode"] == "safe_fallback"
        assert body["guardrail"]["degraded"] is True
