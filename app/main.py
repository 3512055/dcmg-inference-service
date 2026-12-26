"""Minimal FastAPI inference service scaffold with numerical guardrail hooks."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.guardrails import evaluate_tensor_health

app = FastAPI(
    title="DCMG-Net Inference Service",
    version="0.1.0",
    description="Python FastAPI service scaffold with NaN/Inf circuit-breaker guards.",
)


class PredictRequest(BaseModel):
    rgb_mean_luminance: float = Field(..., ge=0.0, le=1.0, description="Normalized RGB mean luminance")
    sample_scores: list[float] = Field(default_factory=lambda: [0.85, 0.72])
    feature_variance: float = Field(default=0.12)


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
