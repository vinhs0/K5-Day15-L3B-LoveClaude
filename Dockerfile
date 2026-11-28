# Multi-stage build cho PreBrief (FE React+Vite+Tailwind + BE Python stdlib server.py)
# Tối ưu cho Render Web Service (Runtime: Docker) — không chạm file khung nào.

# ── Stage 1: Build giao diện frontend/dist ───────────────────────────────────
FROM node:22-slim AS fe-builder
WORKDIR /app/frontend

COPY frontend/package.json frontend/package-lock.json* ./
RUN npm ci --no-audit --no-fund || npm install --no-audit --no-fund

COPY frontend/ ./
RUN npm run build

# ── Stage 2: Chạy BE Python + phục vụ tĩnh frontend/dist ─────────────────────
FROM python:3.12-slim
WORKDIR /app

# Mặc định an toàn cho Render (Render tự ghi đè biến PORT khi chạy)
ENV HOST=0.0.0.0 \
    PORT=8000 \
    COOKIE_SECURE=1 \
    DB_PATH=data/prebrief.db \
    PYTHONUNBUFFERED=1

COPY server.py auth.py ./
COPY codebase/ ./codebase/
COPY data/wrong_answers_summary.json data/prebrief.db ./data/
COPY --from=fe-builder /app/frontend/dist ./frontend/dist

EXPOSE 8000

CMD ["python", "server.py"]
