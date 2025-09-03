#!/bin/bash

# Fonction pour attendre que PostgreSQL soit prêt
wait_for_postgres() {
    echo "🔄 Attente de PostgreSQL..."
    while ! nc -z db 5432; do
        echo "⏳ PostgreSQL n'est pas encore prêt, attente..."
        sleep 2
    done
    echo "✅ PostgreSQL est prêt !"
}

# Fonction pour attendre que Redis soit prêt
wait_for_redis() {
    echo "🔄 Attente de Redis..."
    while ! nc -z redis 6379; do
        echo "⏳ Redis n'est pas encore prêt, attente..."
        sleep 2
    done
    echo "✅ Redis est prêt !"
}

# Attendre que les services soient prêts
wait_for_postgres
wait_for_redis

# Application des migrations
echo "🔄 Application des migrations..."
python manage.py migrate --noinput

# Collecte des fichiers statiques
echo "📦 Collecte des fichiers statiques..."
python manage.py collectstatic --noinput

# Démarrage du serveur
echo "🚀 Démarrage du serveur Django..."
exec python manage.py runserver 0.0.0.0:8000 