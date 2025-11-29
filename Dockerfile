# syntax=docker/dockerfile:1

ARG PYTHON_VERSION=3.11
FROM python:${PYTHON_VERSION}-slim as base

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends cron && \
    rm -rf /var/lib/apt/lists/*
RUN --mount=type=cache,target=/root/.cache/pip \
    --mount=type=bind,source=requirements.txt,target=requirements.txt \
    python -m pip install -r requirements.txt
COPY . .

# db update script
RUN echo "0 */6 * * * cd /app && /usr/local/bin/python src/scripts/update_from_API.py >> /var/log/cron.log 2>&1" | crontab -
RUN mkdir -p /app/data && chmod 777 /app/data
RUN touch /var/log/cron.log

EXPOSE 8000
CMD python src/scripts/update_from_API.py || true && \
    cron && \
    uvicorn src.app.main:app --host=0.0.0.0 --port=8000 --reload
