# Image de l'API Water Potability (TP5)
# Construction depuis la racine du dépôt :
#   docker build -f docker/Dockerfile -t water-api .

# Même version de Python que celle qui a entraîné le modèle (api/model/MLmodel)
FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# libgomp1 : requis par XGBoost ; curl : utilisé par le HEALTHCHECK
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 1) Dépendances d'abord : cette couche reste en cache tant que requirements.txt ne change pas
COPY requirements.txt .
RUN pip install -r requirements.txt

# 2) Code de l'API + modèle exporté (api/model)
COPY api/ ./api/

# Utilisateur non root ; /mlflow sert de volume au service MLflow du docker-compose
RUN useradd --create-home appuser \
    && mkdir -p /mlflow \
    && chown -R appuser:appuser /app /mlflow
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD curl -fs http://localhost:8000/health || exit 1

CMD ["uvicorn", "api.app:app", "--host", "0.0.0.0", "--port", "8000"]
