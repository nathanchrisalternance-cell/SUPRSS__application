# Dockerfile pour SuprSS - Application de gestion de flux RSS
FROM python:3.13-slim

# Variables d'environnement Python
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Installer les dépendances système
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    libxml2-dev \
    libxslt1-dev \
    libffi-dev \
    libssl-dev \
    curl \
    netcat-openbsd \
    git \
    && rm -rf /var/lib/apt/lists/*

# Créer l'utilisateur non-root
RUN groupadd -r suprss && useradd -r -g suprss suprss

# Créer le répertoire de travail
WORKDIR /app

# Copier les fichiers de dépendances
COPY backend/pyproject.toml backend/uv.lock ./

# Installer uv (gestionnaire moderne pour Python)
RUN pip install uv

# Installer les dépendances Python
RUN uv pip install --system -r pyproject.toml

# Copier le code source
COPY backend/ ./

# Créer les répertoires nécessaires
RUN mkdir -p /app/static /app/media /app/logs

# Copier le script d’entrée et corriger les fins de ligne Windows (LF obligatoire)
COPY backend/entrypoint.sh /entrypoint.sh
RUN sed -i 's/\r$//' /entrypoint.sh && chmod +x /entrypoint.sh

# Changer les permissions
RUN chown -R suprss:suprss /app

# Passer à l’utilisateur non-root
USER suprss

# Exposer le port Django
EXPOSE 8000

# Point d’entrée
ENTRYPOINT ["/entrypoint.sh"]
