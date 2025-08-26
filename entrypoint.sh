#!/bin/bash

# Script d'entrée pour Docker - SuprSS
set -e

echo "🚀 Démarrage de SuprSS..."

# Attendre que la base de données soit prête
echo "⏳ Attente de la base de données..."
while ! nc -z $DB_HOST 5432; do
  sleep 1
done
echo "✅ Base de données prête"

# Attendre que Redis soit prêt
echo "⏳ Attente de Redis..."
while ! nc -z $REDIS_HOST 6379; do
  sleep 1
done
echo "✅ Redis prêt"

# Appliquer les migrations
echo "🔄 Application des migrations..."
python manage.py migrate --noinput

# Collecter les fichiers statiques
echo "📁 Collecte des fichiers statiques..."
python manage.py collectstatic --noinput

# Créer un superutilisateur si nécessaire
if [ "$CREATE_SUPERUSER" = "true" ]; then
    echo "👑 Création du superutilisateur..."
    python manage.py shell << EOF
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@suprss.com', 'admin123')
    print('Superutilisateur créé: admin/admin123')
else:
    print('Superutilisateur existe déjà')
EOF
fi

# Vérifier la santé de l'application
echo "🏥 Vérification de la santé de l'application..."
python manage.py check --deploy

echo "🎉 SuprSS est prêt !"

# Exécuter la commande passée
exec "$@" 