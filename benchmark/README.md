# 并发压测规划（Python `Locust`）

使用纯 Python 工具 `Locust` 压测 `/predict` 接口，重点记录：
- 并发数：10 / 50 / 100
- 核心指标：RPS、P50、P95、P99 延迟、错误率
- 对比维度：FP32 vs FP16（接入真实 ONNX Runtime 后填充）
