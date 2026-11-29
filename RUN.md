# Run

```powershell
winget install --id Python.Python.3.12 -e --source winget
winget install --id astral-sh.uv -e --source winget
Set-Alias uv "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\astral-sh.uv_Microsoft.Winget.Source_8wekyb3d8bbwe\uv.exe"
cd C:\projects\hs-ai-service
uv sync
docker compose -f ..\hs-infra\docker-infra.yml up -d postgres-ai mongodb
uv run alembic upgrade head
```

# API

```powershell
cd C:\projects\hs-ai-service
uv run uvicorn homespace_ai.main:app --app-dir src --host 0.0.0.0 --port 8084 --reload
```

# Worker

```powershell
cd C:\projects\hs-ai-service
uv run python -m homespace_ai.knowledge.ingestion.worker
```

# Tài liệu RAG mặc định

API tự nạp các file trong `src/homespace_ai/knowledge/seed/` khi khởi động: thêm file còn thiếu và nạp bản mới khi nội dung file đổi. File trong repo đổi nội dung thì ghi đè cả bản admin đã upload; file không đổi thì giữ nguyên bản admin. Tài liệu đã lưu trữ không bị nạp lại. Worker phải chạy để tạo chunk.

# Production trên Dokploy

Tạo một Compose service, chọn `compose.production.yml` và dán nội dung `.env.prod`
vào mục Environment của service đó. `.env.prod` được giữ ngoài Git vì chứa khóa và mật khẩu.
Compose nhận biến từ môi trường Dokploy; không cần đưa file chứa bí mật vào repository.

- Dùng mạng `hs-network` đã tạo bởi infra. PostgreSQL AI là `postgres-ai:5432`,
  MongoDB là `mongodb:27017`, Eureka là `hs-discovery-server:8761`, Gateway là
  `hs-gateway-server:8080`. Dùng cổng nội bộ của container, không dùng cổng localhost trên máy dev.
- `GATEWAY_INTERNAL_SECRET` phải khớp Gateway production. Thông tin PostgreSQL AI và
  MongoDB lấy từ `.env.prod` của infra; mật khẩu trong URL phải được URL-encode.
  Các model, giới hạn và khóa OpenAI được giữ theo `.env` của AI.
- `AI_IMAGE` phải là image Linux đã build và publish, có package `homespace_ai`,
  `alembic.ini`, thư mục `migrations` và các tài nguyên đóng gói của ứng dụng.
  Workflow `.github/workflows/publish-image.yml` tự chạy khi push `master`, kiểm thử,
  build image CPU và kiểm tra image trước khi đẩy lên Docker Hub với tag commit và `latest`.
  Hai Actions secrets `DOCKERHUB_USERNAME` và `DOCKERHUB_TOKEN` dùng như các service khác.
- Migration chạy một lần trước API. Worker khởi động sau khi API healthy để tránh
  hai tiến trình tải model cùng lúc. API dùng một process, không bật `--reload`.
  API và worker dùng chung volume `hs-ai-models` tại `/app/models_cache`.
- Không publish cổng 8084 ra host; Gateway gọi AI qua Eureka trên mạng nội bộ.
  Lần đầu khởi động cần tải model embedding nên có thể chậm hơn các lần sau.

Kiểm tra cấu hình mà không khởi động container hoặc in bí mật:

```powershell
docker compose --env-file .env.prod -f compose.production.yml config --quiet
```

Trên Dokploy, thực hiện lần lượt:

1. Trong project `homespace`, environment `production`, chọn **Create Service → Compose**,
   đặt tên `ai` và chọn **Docker Compose**, không chọn Docker Stack.
2. Chọn nguồn GitHub `homespace-platform/hs-ai-service`, branch `master`, compose path
   `./compose.production.yml`.
3. Dán toàn bộ `.env.prod` vào **Environment**. Giữ
   `AI_IMAGE=nvminh162/hs-ai-service:latest`, hoặc dùng tag commit cụ thể để cố định bản phát hành.
4. Chờ workflow **Build and publish AI Service** trên GitHub thành công rồi chọn **Deploy**.
5. Trong danh sách container, `hs-ai-migrate` kết thúc với exit code `0` là bình thường.
   `hs-ai-service` và `hs-ai-worker` tiếp tục chạy. Xem log từng container để kiểm tra
   migration, tải model, đăng ký Eureka và heartbeat của worker.

Một Compose service quản lý cả ba container, dùng cùng image với ba lệnh khác nhau.
Worker không có HTTP endpoint hoặc domain. Không cần đổi Advanced để gắn network vì
`hs-network` đã được khai báo trong file compose.
