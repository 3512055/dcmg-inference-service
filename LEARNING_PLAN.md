# 4 周学习与交付计划（Python 后端开发）

## Week 1：FastAPI 异步与请求治理
- [ ] 安装 `fastapi uvicorn`，本地启动 `app/main.py` 并通过 `/docs` Swagger 验证接口契约。
- [ ] 完善 `app/guardrails.py`：补充连续异常触发熔断（Circuit Breaker）与半开恢复逻辑。

## Week 2：Python `Locust` 压测与 P99 分析
- [ ] 编写 `benchmark/locustfile.py`，模拟 10/50/100 并发请求。
- [ ] 在 `README.md` 记录 FP32 vs FP16（或 Mock vs 批量队列）的 RPS 与 P95/P99 延迟。

## Week 3：补齐后端核心八股（用实验替代死记）
- [ ] 整理 `notes/`：Python `asyncio` 与 GIL 的边界、MySQL 索引失效案例、Redis 缓存穿透/击穿/雪崩、TCP 三次握手与 HTTP/2（结合数通网络基础）。

## Week 4：安全加固与容器化
- [ ] 增加 API Key 鉴权依赖、请求大小限制与基础 `Dockerfile`。
