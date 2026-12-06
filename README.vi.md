<div align="center">

# HomeSpace AI Service

**Trợ lý AI, tìm kiếm ngữ nghĩa, gợi ý giá và kiểm duyệt tin đăng của HomeSpace.**

**Tiếng Việt** · [English](README.md)

![Python 3.12](https://img.shields.io/badge/Python%203.12-2563eb?style=flat-square) ![FastAPI](https://img.shields.io/badge/FastAPI-2563eb?style=flat-square) ![pgvector](https://img.shields.io/badge/pgvector-2563eb?style=flat-square) ![MongoDB](https://img.shields.io/badge/MongoDB-2563eb?style=flat-square) ![scikit-learn](https://img.shields.io/badge/scikit--learn-2563eb?style=flat-square) ![Last commit](https://img.shields.io/github/last-commit/homespace-platform/hs-ai-service?style=flat-square&label=last%20commit) ![Commits](https://img.shields.io/github/commit-activity/t/homespace-platform/hs-ai-service?style=flat-square&label=commits) [![CI](https://img.shields.io/github/actions/workflow/status/homespace-platform/hs-ai-service/publish-image.yml?style=flat-square&label=build)](https://github.com/homespace-platform/hs-ai-service/actions)

</div>

---

## Tổng quan

`hs-ai-service` tạo nên trải nghiệm hội thoại của HomeSpace: trả lời người thuê/chủ nhà bằng RAG trên kho tri thức do admin quản lý, tìm tin qua tool gọi Core API (qua gateway), gợi ý giá thuê bằng mô hình đã huấn luyện và tự động kiểm duyệt tin đăng. Service chạy cổng `8084` và đăng ký Eureka.

## Tính năng chính

- **Trợ lý RAG** — embedding e5 trong pgvector, cấu hình chunking/ngưỡng truy xuất, worker nhúng chạy nền.
- **Tư vấn người thuê** — hỏi khu vực, loại hình, ngân sách, số người; nhớ trạng thái tìm kiếm, so sánh phòng bằng bảng và dùng tiện ích xung quanh.
- **Tool calling** — tin đăng, lịch hẹn, yêu cầu thuê, hợp đồng theo đúng quyền của người dùng.
- **Gợi ý giá** — mô hình scikit-learn huấn luyện ở `hs-machine-learning`.
- **Kiểm duyệt tin** — AI tự động rà soát tin đăng được gửi lên.
- **Chat khách** — câu hỏi ẩn danh có giới hạn tần suất.

## Vai trò trong hệ thống

| | |
|---|---|
| **Cổng / điểm truy cập** | `8084` |
| **Phụ thuộc** | PostgreSQL + pgvector, MongoDB, Gateway (Core API), OpenAI-compatible LLM, Eureka |
| **Được dùng bởi** | Web, Mobile and Admin via the gateway |
| **Triển khai** | Docker image → Dokploy Compose |

### Kiến trúc

```mermaid
flowchart LR
    web["Web<br/>Next.js"] & mobile["Mobile<br/>Expo"] & admin["Admin<br/>React + Vite"] --> gw["API Gateway<br/>:8080"]
    gw --> core["Core API<br/>:8081"] & ai["AI Service<br/>:8084"] & chat["Chat<br/>:8082"] & news["News<br/>:8083"] & notif["Notification<br/>:8085"]
    gw -. discovery .-> eureka["Discovery<br/>:8761"]
    kc["Keycloak"] -. JWT .-> gw
    core --> pg[("PostgreSQL")] & redis[("Redis")]
    core --> chain["Smart contracts<br/>Sepolia"]
    ai --> pgv[("pgvector")] & mongo[("MongoDB")]
    ai -. price model .- ml["Machine learning lab"]
    chat & news & notif --> mongo
    core & chat & news & kc --> kafka{{"Kafka"}} --> notif
    classDef cur fill:#2563eb,stroke:#1e3a8a,color:#fff,stroke-width:3px
    class ai cur
```

## Công nghệ

| Hạng mục | Công nghệ |
|---|---|
| Language | Python 3.12 |
| Framework | FastAPI, Pydantic, SQLAlchemy (async), Alembic |
| Data | PostgreSQL + pgvector, MongoDB |
| ML | sentence-transformers (e5), PyTorch, scikit-learn |
| Tooling | uv, pytest |

## Bắt đầu

**Yêu cầu:** Python 3.12, [uv](https://docs.astral.sh/uv/), Docker (PostgreSQL-AI và MongoDB từ `hs-infra`).

**Chạy local**

```bash
uv sync
docker compose -f ../hs-infra/docker-compose.yml up -d postgres-ai mongodb
cp .env.example .env
uv run alembic upgrade head
uv run uvicorn homespace_ai.main:app --app-dir src --host 0.0.0.0 --port 8084 --reload
```

**Kiểm thử và build**

```bash
uv run pytest
```

## Cấu hình

Biến môi trường (xem `.env.example`): `AI_DATABASE_URL`, `AI_MONGODB_URI`, `GATEWAY_*`, `EMBEDDING_*`, `RETRIEVAL_*`, `GENERATION_*`, `OPENAI_*`, `LISTING_AI_REVIEW_*`. Worker nhúng chạy ngay trong tiến trình API; tài liệu tri thức mặc định ở `src/homespace_ai/knowledge/seed/` được nạp khi khởi động.

## Cấu trúc thư mục

| Đường dẫn | Mô tả |
|---|---|
| `src/homespace_ai/api/` | HTTP API (v1) |
| `src/homespace_ai/tools/` | Tool calling |
| `src/homespace_ai/knowledge/` | Nạp RAG và tài liệu mặc định |
| `src/homespace_ai/pricing/` | Chạy mô hình giá |
| `src/homespace_ai/property_search/` | Tìm phòng cho người thuê |
| `migrations/` | Alembic migration |
| `docs/` | Kiến trúc và ghi chú tính năng |

## Tài liệu

- [Kiến trúc](docs/ARCHITECTURE.md)
- [Hướng dẫn chạy](RUN.md)
- [Tool calling cho tin đăng](docs/LISTING_TOOL_CALLING.md)
- [Ghi chú chi tiết hành vi tư vấn](docs/DEV_NOTES.md)
- [Hệ thống schema](SCHEMA-SYSTEM.md)

## Repo liên quan

[`hs-machine-learning`](https://github.com/homespace-platform/hs-machine-learning) · [`hs-core-api`](https://github.com/homespace-platform/hs-core-api) · [`hs-gateway-server`](https://github.com/homespace-platform/hs-gateway-server) · [`hs-infra`](https://github.com/homespace-platform/hs-infra)

---

<div align="center">

Thuộc **[Nền tảng HomeSpace](https://github.com/homespace-platform)**

</div>
