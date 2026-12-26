"""Numerical stability guardrail for inference outputs (FP16 NaN/Inf & variance floor)."""

from __future__ import annotations

import math
from typing import Any, Sequence

VARIANCE_FLOOR = 0.08


def evaluate_tensor_health(
    scores: Sequence[float],
    feature_variance: float,
    variance_floor: float = VARIANCE_FLOOR,
) -> dict[str, Any]:
    """Detect non-finite values or variance collapse and trigger fallback flag."""
    has_non_finite = (not math.isfinite(feature_variance)) or any(
        not math.isfinite(s) for s in scores
    )
    variance_collapsed = math.isfinite(feature_variance) and feature_variance < variance_floor
    degraded = has_non_finite or variance_collapsed

    reasons: list[str] = []
    if has_non_finite:
        reasons.append("non_finite_output_detected")
    if variance_collapsed:
        reasons.append(f"feature_variance_below_floor({feature_variance:.4f} < {variance_floor})")

    return {
        "degraded": degraded,
        "action": "fallback_fp32_or_ir_safe_branch" if degraded else "normal",
        "reasons": reasons,
    }
