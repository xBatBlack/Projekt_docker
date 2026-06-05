# Wymaganie 4: Dockerfile i obrazy aplikacyjne - Główne usługi aplikacyjne są budowane z własnych Dockerfile.
# Wymaganie 4: Dockerfile i obrazy aplikacyjne - Minimum jeden Dockerfile używa multi-stage build, ma dockerignore i nie uruchamia aplikacji jako root.

# ETAP 1: Budowanie (Multi-stage build)
FROM python:3.11-slim AS builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# ETAP 2: Środowisko uruchomieniowe
FROM python:3.11-slim

# Instalacja narzędzia curl (niezbędnego do działania healthchecka)
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

# Tworzenie nieuprzywilejowanego użytkownika (nie uruchamia aplikacji jako root)
RUN useradd -m -s /bin/bash appuser

WORKDIR /app
COPY --from=builder /root/.local /home/appuser/.local
COPY . .

RUN chown -R appuser:appuser /app

ENV PATH=/home/appuser/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1

# Zmiana użytkownika na non-root przed startem
USER appuser

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]