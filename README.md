# dcmg-inference-service

> **职业定位**：Python 后端开发工程师（`FastAPI` + `asyncio` + `ONNX/FP16` + `Locust`）
> **核心理念**：把论文中“防止 FP16 BatchNorm 方差坍塌”的数值稳定性思想，转化为线上高可用推理服务的 **`NaN/Inf` 数值异常熔断降级器** 与异步限流架构。

---

## 系统链路（前置痛点 → 服务机制）

- **背景痛点**：深度学习模型直接上线 FP16 推理时，高并发突发流量容易打满显存（OOM），极端输入也可能触发半精度数值溢出（`NaN`/`Inf`）。
- **核心机制（纯 Python 主栈）**：
  1. **API 网关层（`FastAPI` + `Pydantic`）**：严格输入校验、健康检查 `/health` 与结构化错误码。
  2. **数值熔断降级器（`app/guardrails.py`）**：实时检查输出置信度/特征方差是否包含 `NaN`/`Inf` 或低于安全下界 `0.08`，触发时自动降级为安全分支或返回告警标识。
  3. **压测与性能优化（`Locust`）**：使用纯 Python 压测工具评估并发场景下的 P50 / P95 / P99 延迟与吞吐量。

---

## 目录结构

```text
dcmg-inference-service/
├── README.md
├── LEARNING_PLAN.md
├── .gitignore
├── app/
│   ├── main.py          # FastAPI 服务骨架（含 /health 与 /predict 契约）
│   └── guardrails.py    # NaN/Inf 与方差下界熔断降级器
├── benchmark/
│   └── README.md        # Python Locust 并发压测方案与 FP32 vs FP16 对比表模板
└── notes/
    └── README.md        # Python 异步/GIL、MySQL/Redis 与数通网络（TCP/HTTP）面试笔记
```
