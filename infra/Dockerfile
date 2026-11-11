# FisioMAPA — API FastAPI + SPA estático. Banco: Oracle FIAP (variáveis ORACLE_*).
# Build: docker build -f infra/Dockerfile -t fisiomapa-api .
# Run:   docker run -p 8000:8000 --env-file src/api/.env fisiomapa-api

FROM node:22-alpine AS web
WORKDIR /app/web
COPY web/package.json web/package-lock.json* ./
RUN npm ci
COPY web/ ./
# Mesma origem: /api no container; sem VITE_API_URL no build.
ENV VITE_API_URL=
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
ENV WEB_DIST=/app/web/dist
COPY requirements-api.txt .
RUN pip install --no-cache-dir -r requirements-api.txt
COPY src ./src
COPY models/metricas.json ./models/metricas.json
COPY --from=web /app/web/dist ./web/dist
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "src.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
