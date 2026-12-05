# Stage 1: Build React frontend
FROM node:24-bookworm-slim AS frontend-builder

WORKDIR /build

COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

COPY frontend/ ./
RUN npm run build


# Stage 2: Python application
FROM python:3.12-slim-bookworm AS backend

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY backend/requirements.txt /tmp/requirements.txt

RUN pip install --no-cache-dir \
    -r /tmp/requirements.txt

RUN groupadd --gid 10001 supplyaxis \
    && useradd --uid 10001 \
       --gid 10001 --create-home supplyaxis

COPY --chown=10001:10001 backend/ ./backend/
COPY --chown=10001:10001 supplyaxis_ai/ ./supplyaxis_ai/
COPY --chown=10001:10001 data/shipments.json ./data/

RUN chown -R 10001:10001 /app

USER supplyaxis


# Stage 3: Automated testing
FROM backend AS test

COPY --chown=10001:10001 tests/ ./tests/

RUN APP_ENV=development STORAGE_BACKEND=local \
    python -m pytest tests/ -q \
    && touch /tmp/tests-passed


# Stage 4: Production runtime
FROM backend AS production

COPY --from=test /tmp/tests-passed /tmp/tests-passed

COPY --from=frontend-builder \
    --chown=10001:10001 \
    /build/dist /app/frontend/dist

ENV APP_ENV=production \
    STORAGE_BACKEND=local

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s \
    --start-period=30s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=3)"

CMD ["python", "-m", "uvicorn", \
     "backend.app.main:app", \
     "--host", "0.0.0.0", \
     "--port", "8000", \
     "--workers", "1"]
