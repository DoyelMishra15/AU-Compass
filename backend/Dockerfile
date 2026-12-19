FROM node:22-alpine AS widget-build
WORKDIR /widget
COPY frontend/widget/package.json frontend/widget/package-lock.json ./
RUN npm ci
COPY frontend/widget/ ./
RUN mkdir -p dist && npm run build

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app/backend

WORKDIR /app

COPY backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY backend /app/backend
COPY config /app/config
COPY frontend/demo /app/frontend/demo
COPY --from=widget-build /widget/dist /app/frontend/widget/dist

RUN mkdir -p /app/data

EXPOSE 10000

CMD ["sh", "-c", "uvicorn app.main:app --app-dir /app/backend --host 0.0.0.0 --port ${PORT:-10000}"]
