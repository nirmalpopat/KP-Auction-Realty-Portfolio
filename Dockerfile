FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# System fonts for ReportLab & Instagram creative rendering + curl for healthchecks
RUN apt-get update && apt-get install -y --no-install-recommends \
    fonts-dejavu-core \
    fonts-liberation \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt

COPY backend /app/backend

WORKDIR /app/backend

EXPOSE 8001

CMD ["gunicorn", "bankauction_backend.wsgi:application", "--bind", "0.0.0.0:8001", "--workers", "2", "--threads", "4", "--timeout", "120"]
