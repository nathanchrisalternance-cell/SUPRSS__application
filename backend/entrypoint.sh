#!/bin/bash

# Script d'entrée simplifié pour Docker - SuprSS
set -e

echo "🚀 Démarrage de SuprSS..."

# Attendre un peu que les services soient prêts
echo "⏳ Attente des services..."
sleep 10

# Appliquer les migrations
echo "🔄 Application des migrations..."
python manage.py migrate --noinput

# Collecter les fichiers statiques (désactivé pour le développement)
echo "📁 Collecte des fichiers statiques (désactivée pour le développement)..."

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

echo "🎉 SuprSS est prêt !"

# Exécuter la commande passée
exec "$@" 