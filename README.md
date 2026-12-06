<div align="center">

# HomeSpace AI Service

**AI assistant, semantic search, price suggestion and listing moderation for HomeSpace.**

**English** · [Tiếng Việt](README.vi.md)

![Python 3.12](https://img.shields.io/badge/Python%203.12-2563eb?style=flat-square) ![FastAPI](https://img.shields.io/badge/FastAPI-2563eb?style=flat-square) ![pgvector](https://img.shields.io/badge/pgvector-2563eb?style=flat-square) ![MongoDB](https://img.shields.io/badge/MongoDB-2563eb?style=flat-square) ![scikit-learn](https://img.shields.io/badge/scikit--learn-2563eb?style=flat-square) ![Last commit](https://img.shields.io/github/last-commit/homespace-platform/hs-ai-service?style=flat-square&label=last%20commit) ![Commits](https://img.shields.io/github/commit-activity/t/homespace-platform/hs-ai-service?style=flat-square&label=commits) [![CI](https://img.shields.io/github/actions/workflow/status/homespace-platform/hs-ai-service/publish-image.yml?style=flat-square&label=build)](https://github.com/homespace-platform/hs-ai-service/actions)

</div>

---

## Overview

`hs-ai-service` powers the conversational experience of HomeSpace. It answers renter and landlord questions with retrieval-augmented generation over an admin-managed knowledge base, searches listings through tools that call the Core API via the gateway, suggests a monthly rent with a trained model and reviews listings automatically. It runs on port `8084` and registers in Eureka.

## Key features

- **RAG assistant** — e5 embeddings in pgvector, configurable chunking and retrieval thresholds, background embedding worker.
- **Renter advisory** — collects area, type, budget and household, remembers search state, compares rooms in tables and uses nearby places.
- **Tool calling** — listings, appointments, rental requests and contracts with the user's own permissions.
- **Price suggestion** — scikit-learn model trained in `hs-machine-learning`.
- **Listing moderation** — automatic AI review of submitted listings.
- **Guest chat** — rate-limited anonymous questions.

## Role in the platform

| | |
|---|---|
| **Port / endpoint** | `8084` |
| **Depends on** | PostgreSQL + pgvector, MongoDB, Gateway (Core API), OpenAI-compatible LLM, Eureka |
| **Used by** | Web, Mobile and Admin via the gateway |
| **Deployment** | Docker image → Dokploy Compose |

### Architecture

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

## Tech stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| Framework | FastAPI, Pydantic, SQLAlchemy (async), Alembic |
| Data | PostgreSQL + pgvector, MongoDB |
| ML | sentence-transformers (e5), PyTorch, scikit-learn |
| Tooling | uv, pytest |

## Getting started

**Prerequisites:** Python 3.12, [uv](https://docs.astral.sh/uv/), Docker (PostgreSQL-AI and MongoDB from `hs-infra`).

**Run locally**

```bash
uv sync
docker compose -f ../hs-infra/docker-compose.yml up -d postgres-ai mongodb
cp .env.example .env
uv run alembic upgrade head
uv run uvicorn homespace_ai.main:app --app-dir src --host 0.0.0.0 --port 8084 --reload
```

**Test and build**

```bash
uv run pytest
```

## Configuration

Environment variables (see `.env.example`): `AI_DATABASE_URL`, `AI_MONGODB_URI`, `GATEWAY_*`, `EMBEDDING_*`, `RETRIEVAL_*`, `GENERATION_*`, `OPENAI_*`, `LISTING_AI_REVIEW_*`. The embedding worker runs inside the API process, and default knowledge files in `src/homespace_ai/knowledge/seed/` are loaded at startup.

## Project structure

| Path | Description |
|---|---|
| `src/homespace_ai/api/` | HTTP API (v1) |
| `src/homespace_ai/tools/` | Tool-calling adapters |
| `src/homespace_ai/knowledge/` | RAG ingestion and seed documents |
| `src/homespace_ai/pricing/` | Price model runtime |
| `src/homespace_ai/property_search/` | Renter search |
| `migrations/` | Alembic migrations |
| `docs/` | Architecture and feature notes |

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Run guide](RUN.md)
- [Listing tool calling](docs/LISTING_TOOL_CALLING.md)
- [Detailed advisory behaviour notes](docs/DEV_NOTES.md)
- [Schema system](SCHEMA-SYSTEM.md)

## Related repositories

[`hs-machine-learning`](https://github.com/homespace-platform/hs-machine-learning) · [`hs-core-api`](https://github.com/homespace-platform/hs-core-api) · [`hs-gateway-server`](https://github.com/homespace-platform/hs-gateway-server) · [`hs-infra`](https://github.com/homespace-platform/hs-infra)

---

<div align="center">

Part of **[HomeSpace Platform](https://github.com/homespace-platform)**

</div>
