# 🐳 Docker pour SuprSS

Ce document explique comment utiliser Docker pour déployer et développer l'application SuprSS.

## 📋 Prérequis

- Docker Engine 20.10+
- Docker Compose 2.0+
- Au moins 4GB de RAM disponible
- Au moins 10GB d'espace disque

## 🚀 Démarrage rapide

### 1. Cloner le projet
```bash
git clone <repository-url>
cd suprss_application
```

### 2. Lancer l'application
```bash
# Lancer tous les services
docker-compose up -d

# Ou lancer en mode développement (avec logs)
docker-compose up
```

### 3. Accéder à l'application
- **Application principale** : http://localhost:8000
- **Documentation Swagger** : http://localhost/swagger/
- **Interface d'administration** : http://localhost/admin/
- **Celery Flower** : http://localhost/flower/
- **Prometheus** : http://localhost:9090
- **Grafana** : http://localhost:3000 (admin/admin)

## 🏗️ Architecture des services

### Services principaux
- **`web`** : Application Django principale
- **`celery`** : Workers Celery pour les tâches asynchrones
- **`celery-beat`** : Planificateur de tâches Celery
- **`flower`** : Interface de surveillance Celery

### Services de données
- **`db`** : Base de données PostgreSQL
- **`redis`** : Cache et broker de messages

### Services d'infrastructure
- **`nginx`** : Reverse proxy et serveur web
- **`prometheus`** : Collecte de métriques
- **`grafana`** : Visualisation des métriques
- **`elasticsearch`** : Moteur de recherche (optionnel)
- **`kibana`** : Interface de visualisation des logs (optionnel)

## ⚙️ Configuration

### Variables d'environnement
Les variables d'environnement sont définies dans le `docker-compose.yml` :

```yaml
environment:
  - DEBUG=True
  - DATABASE_URL=postgresql://suprss:suprss_password@db:5432/suprss_db
  - REDIS_URL=redis://redis:6379/0
  - SECRET_KEY=your-secret-key-change-in-production
```

### Fichiers de configuration
- **Nginx** : `docker/nginx/nginx.conf`
- **Prometheus** : `docker/prometheus/prometheus.yml`
- **PostgreSQL** : `docker/postgres/init.sql`

## 🔧 Commandes utiles

### Gestion des services
```bash
# Démarrer tous les services
docker-compose up -d

# Arrêter tous les services
docker-compose down

# Redémarrer un service spécifique
docker-compose restart web

# Voir les logs d'un service
docker-compose logs -f web

# Voir le statut des services
docker-compose ps
```

### Base de données
```bash
# Créer et appliquer les migrations
docker-compose exec web python manage.py migrate

# Créer un superutilisateur
docker-compose exec web python manage.py createsuperuser

# Accéder au shell PostgreSQL
docker-compose exec db psql -U suprss -d suprss_db
```

### Développement
```bash
# Installer de nouvelles dépendances
docker-compose exec web pip install <package>

# Lancer les tests
docker-compose exec web python manage.py test

# Collecter les fichiers statiques
docker-compose exec web python manage.py collectstatic
```

### Maintenance
```bash
# Nettoyer les volumes non utilisés
docker volume prune

# Nettoyer les images non utilisées
docker image prune

# Nettoyer tout (attention !)
docker system prune -a
```

## 📊 Monitoring et observabilité

### Métriques Prometheus
- Métriques Django (via django-prometheus)
- Métriques Celery
- Métriques système (CPU, mémoire, disque)
- Métriques réseau

### Logs
- Logs d'application dans `logs_volume`
- Logs Nginx
- Logs PostgreSQL
- Logs Redis

### Dashboards Grafana
- Vue d'ensemble de l'application
- Métriques de performance
- Métriques des tâches Celery
- Métriques de la base de données

## 🔒 Sécurité

### Headers de sécurité
- X-Frame-Options
- X-Content-Type-Options
- X-XSS-Protection
- Content-Security-Policy
- Strict-Transport-Security (HTTPS)

### Rate limiting
- API : 10 requêtes/seconde
- Login : 5 tentatives/minute
- Admin : 10 requêtes/seconde

### Authentification
- JWT tokens pour l'API
- Sessions Django pour l'admin
- Permissions granulaires par utilisateur

## 🚀 Déploiement en production

### 1. Modifier la configuration
```bash
# Copier le fichier d'exemple
cp docker-compose.yml docker-compose.prod.yml

# Modifier les variables d'environnement
- DEBUG=False
- SECRET_KEY=<votre-clé-secrète>
- ALLOWED_HOSTS=<votre-domaine>
```

### 2. Configurer SSL
```bash
# Créer les certificats SSL
mkdir -p docker/nginx/ssl
# Placer vos certificats dans ce dossier
```

### 3. Lancer en production
```bash
docker-compose -f docker-compose.prod.yml up -d
```

## 🐛 Dépannage

### Problèmes courants

#### Service ne démarre pas
```bash
# Vérifier les logs
docker-compose logs <service-name>

# Vérifier le statut
docker-compose ps

# Redémarrer le service
docker-compose restart <service-name>
```

#### Base de données inaccessible
```bash
# Vérifier la connexion
docker-compose exec web python manage.py dbshell

# Vérifier les variables d'environnement
docker-compose exec web env | grep DATABASE
```

#### Problèmes de permissions
```bash
# Corriger les permissions des volumes
sudo chown -R $USER:$USER ./backend
```

### Logs et debugging
```bash
# Logs en temps réel
docker-compose logs -f

# Logs d'un service spécifique
docker-compose logs -f web

# Accéder au shell d'un conteneur
docker-compose exec web bash
```

## 📚 Ressources additionnelles

- [Documentation Docker](https://docs.docker.com/)
- [Documentation Docker Compose](https://docs.docker.com/compose/)
- [Documentation Django](https://docs.djangoproject.com/)
- [Documentation Celery](https://docs.celeryproject.org/)
- [Documentation Prometheus](https://prometheus.io/docs/)
- [Documentation Grafana](https://grafana.com/docs/)

## 🤝 Contribution

Pour contribuer au projet :

1. Fork le repository
2. Créer une branche pour votre fonctionnalité
3. Tester avec Docker
4. Soumettre une pull request

## 📞 Support

En cas de problème :
- Créer une issue sur GitHub
- Consulter la documentation
- Contacter l'équipe de développement

---

**Note** : Ce fichier est généré automatiquement. Pour les mises à jour, consultez la documentation officielle du projet. 