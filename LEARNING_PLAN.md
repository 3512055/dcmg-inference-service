# 4 周生产级后端学习与二次开发计划（对标视频 3 / 4 / 5 + `s3rius/FastAPI-template`）

> **精读与二开底座**：[`s3rius/FastAPI-template`](https://github.com/s3rius/FastAPI-template)（MIT · 2.8k+ Stars · ~2.5 MB）
> **参考规范手册**：[`zhanymkanov/fastapi-best-practices`](https://github.com/zhanymkanov/fastapi-best-practices)
> **目标**：全程使用 **Python（FastAPI + Redis + RabbitMQ/Celery + Docker + Nginx）**，完整覆盖大厂生产级后端的「高并发缓存与防超卖 → 异步削峰 → 灰度发布与优雅停机 → Metrics/TraceID 线上排障」全链路，并将增量代码与压测数据沉淀到本仓库。

---

## 视频能力点 → 工程模块映射表

| 视频来源 | 核心工程能力 | 本仓库 / 二开落地模块 | 可验证面试指标 |
| :--- | :--- | :--- | :--- |
| 视频 3（全集） | Nginx 负载均衡、MySQL 连接池瓶颈、代码与配置分离、API 网关与限流 | `oss_study/FastAPI-template` 配置中心化 + `app/` 限流与环境变量注入 | 同一 Docker 镜像在 dev/prod 通过 env 无代码修改启动 |
| 视频 4（实战 02） | JWT vs Redis 会话强踢；缓存穿透（空对象/布隆过滤器）；防超卖原子 SQL（`WHERE count > 0`）vs Redis；MQ 异步削峰（1.82s → 20ms） | `benchmark/` 并发压测 + `app/guardrails.py` 扩展防超卖与缓存穿透实验 | Locust 100 并发下超卖数 = 0；引入异步队列后 P99 延迟下降比例 |
| 视频 5（实战 03） | 主分支保护 + PR Review 门禁；Docker + CI/CD；Nginx 5% 灰度发布与回滚；优雅停机（禁 `kill -9`）；Metrics + 全链路 `TraceID` + 告警三步排障 | `s3rius/FastAPI-template` 的 Prometheus + OpenTelemetry 链路 + Nginx 灰度配置 + FastAPI `lifespan` 优雅停机 | 发送 `SIGTERM` 时在途请求 0 失败；单条请求日志可按 `TraceID` 串起网关→服务→DB/MQ |

---

## 分周执行清单（面向学习 + 简历产出）

### Week 1（Day 1–7）：源码精读与可观测性底座（视频 3 & 5）
- [ ] 在本地 `c:\getoffer\oss_study\FastAPI-template` 梳理模板目录结构与启动入口（`lifespan`、依赖注入、配置类 `Settings`）。
- [ ] 精读模板内置的 **Prometheus Metrics** 与 **OpenTelemetry `TraceID`** 中间件实现，画出“请求进入 → 注入 TraceID → 写入日志/下游”的链路图。
- [ ] 在 `notes/s3rius_architecture_study.md` 记录“配置与代码分离（同镜像多环境）”与 FastAPI `lifespan` 优雅停机原理（为什么线上严禁 `kill -9`）。

### Week 2（Day 8–14）：高并发缓存与防超卖二次开发（视频 4）
- [ ] **二开实验 A（JWT + Redis 强踢）**：对比纯 JWT 与 JWT+Redis 黑名单/会话表，实现风控场景下的实时下线接口。
- [ ] **二开实验 B（缓存穿透防御）**：模拟高频查询不存在的 ID，实测对比“无缓存直打 DB” vs “缓存空对象 `SET key NULL EX 60` + 布隆过滤器”的 DB QPS 差异。
- [ ] **二开实验 C（防超卖分级）**：在并发压测下复现“先 `SELECT` 后 `UPDATE`”导致 100 库存卖出 120 份的 Bug，再用原子 SQL（`WHERE count > 0`）与 Redis Lua 原子扣减修复至 0 超卖。

### Week 3（Day 15–21）：异步削峰与数值熔断压测（视频 4 + 论文工程化）
- [ ] **二开实验 D（MQ 异步削峰）**：模拟主链路 20ms + 慢通知/后处理 1,800ms，引入 RabbitMQ/Redis 队列后用 `Locust` 对比同步 vs 异步的 RPS 与 P99 延迟。
- [ ] 结合本仓库 `app/guardrails.py` 的 `NaN/Inf` 与方差下界 `0.08` 熔断器，完成异常注入压测并写入 `README.md` 表格。

### Week 4（Day 22–28）：灰度发布、CI 门禁与排障手册（视频 5）
- [ ] 编写最小可验证的 `docker-compose.yml` + `nginx.conf`（模拟 95% 老版本 + 5% 灰度新版本分流与一键回滚）。
- [ ] 整理 `notes/p0_troubleshooting_playbook.md`（半夜 P0 告警三步排障：回滚止血 → 摘除单机 → 按 `TraceID` 区分自身逻辑 Bug 与下游超时）。
