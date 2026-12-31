"""FastAPI inference service with numerical guardrails and atomic quota control."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from app.db import DEFAULT_DB_PATH, consume_quota_atomic, get_quota, init_db
from app.guardrails import evaluate_tensor_health


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize local database on startup (supports graceful shutdown after yield)."""
    db_path: Path = getattr(app.state, "db_path", DEFAULT_DB_PATH)
    init_db(db_path=db_path)
    yield


app = FastAPI(
    title="DCMG-Net Inference Service",
    version="0.2.0",
    description="Python FastAPI service with NaN/Inf guardrails and atomic quota deduction.",
    lifespan=lifespan,
)
app.state.db_path = DEFAULT_DB_PATH


class PredictRequest(BaseModel):
    rgb_mean_luminance: float = Field(..., ge=0.0, le=1.0, description="Normalized RGB mean luminance")
    sample_scores: list[float] = Field(default_factory=lambda: [0.85, 0.72])
    feature_variance: float = Field(default=0.12)


class QuotaConsumeRequest(BaseModel):
    sku_id: int = Field(default=1, ge=1)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/predict")
def predict(payload: PredictRequest) -> dict[str, Any]:
    health_check = evaluate_tensor_health(
        scores=payload.sample_scores,
        feature_variance=payload.feature_variance,
    )
    optical_enabled = payload.rgb_mean_luminance >= 0.02 and not health_check["degraded"]
    return {
        "optical_enabled": optical_enabled,
        "execution_mode": "dual_branch_fusion" if optical_enabled else "safe_fallback",
        "guardrail": health_check,
    }


@app.get("/api/v1/quota/{sku_id}")
def read_quota(sku_id: int) -> dict[str, int]:
    remaining = get_quota(sku_id, db_path=app.state.db_path)
    if remaining is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="SKU not found")
    return {"sku_id": sku_id, "remaining": remaining}


@app.post("/api/v1/quota/consume")
def consume_quota(payload: QuotaConsumeRequest) -> dict[str, Any]:
    """Consume 1 unit of SKU quota using atomic SQL deduction (zero oversell)."""
    ok = consume_quota_atomic(payload.sku_id, db_path=app.state.db_path)
    if not ok:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Quota exhausted or SKU not found",
        )
    remaining = get_quota(payload.sku_id, db_path=app.state.db_path)
    return {"status": "consumed", "sku_id": payload.sku_id, "remaining": remaining}
