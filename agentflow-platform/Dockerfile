FROM node:22-bookworm-slim AS web
WORKDIR /build
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build
FROM python:3.12-slim AS runtime
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONPATH=/app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN useradd --create-home --uid 10001 agentflow
COPY backend/agentflow ./agentflow
COPY backend/tests ./tests
COPY db ./db
COPY --from=web /build/dist ./web
USER agentflow
EXPOSE 8000
CMD ["uvicorn","agentflow.api:app","--host","0.0.0.0","--port","8000"]
