import requests
import feedparser
import validators
from urllib.parse import urlparse
from django.core.exceptions import ValidationError
from django.conf import settings


class FeedValidator:
    """Service pour valider les URLs de flux RSS"""
    
    def __init__(self, timeout=10):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'SUPRSS/1.0 (Feed Validator)'
        })
    
    def validate_url(self, url):
        """Valider une URL de flux RSS"""
        if not validators.url(url):
            raise ValidationError("L'URL n'est pas valide.")
        
        # Vérifier que c'est une URL HTTP/HTTPS
        parsed = urlparse(url)
        if parsed.scheme not in ['http', 'https']:
            raise ValidationError("L'URL doit utiliser le protocole HTTP ou HTTPS.")
        
        return True
    
    def discover_feed_url(self, site_url):
        """Découvrir l'URL du flux RSS à partir de l'URL du site"""
        try:
            response = self.session.get(site_url, timeout=self.timeout)
            response.raise_for_status()
            
            # Chercher les liens RSS dans le HTML
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Chercher les liens RSS/Atom
            feed_links = []
            
            # Balises link avec type RSS/Atom
            for link in soup.find_all('link', rel='alternate'):
                if link.get('type') in ['application/rss+xml', 'application/atom+xml']:
                    href = link.get('href')
                    if href:
                        if href.startswith('http'):
                            feed_links.append(href)
                        else:
                            # URL relative, la convertir en absolue
                            feed_links.append(requests.compat.urljoin(site_url, href))
            
            # Chercher les liens avec rel="alternate"
            for link in soup.find_all('a', href=True):
                href = link.get('href')
                if any(keyword in href.lower() for keyword in ['rss', 'feed', 'atom', 'xml']):
                    if href.startswith('http'):
                        feed_links.append(href)
                    else:
                        feed_links.append(requests.compat.urljoin(site_url, href))
            
            return feed_links[:5]  # Retourner les 5 premiers liens trouvés
            
        except requests.RequestException as e:
            raise ValidationError(f"Impossible d'accéder au site: {str(e)}")
        except Exception as e:
            raise ValidationError(f"Erreur lors de la découverte du flux: {str(e)}")
    
    def validate_feed_url(self, feed_url):
        """Valider qu'une URL pointe vers un flux RSS valide"""
        try:
            # Vérifier que l'URL est accessible
            response = self.session.get(feed_url, timeout=self.timeout)
            response.raise_for_status()
            
            # Parser le contenu comme flux RSS
            feed = feedparser.parse(response.content)
            
            if feed.bozo:
                raise ValidationError("Le contenu n'est pas un flux RSS valide.")
            
            if not feed.entries:
                raise ValidationError("Le flux RSS ne contient aucun article.")
            
            # Extraire les métadonnées du flux
            feed_info = {
                'title': feed.feed.get('title', ''),
                'description': feed.feed.get('description', ''),
                'language': feed.feed.get('language', ''),
                'updated': feed.feed.get('updated', ''),
                'entries_count': len(feed.entries),
            }
            
            return feed_info
            
        except requests.RequestException as e:
            raise ValidationError(f"Impossible d'accéder au flux: {str(e)}")
        except Exception as e:
            raise ValidationError(f"Erreur lors de la validation du flux: {str(e)}")
    
    def get_feed_info(self, feed_url):
        """Obtenir les informations d'un flux RSS"""
        try:
            response = self.session.get(feed_url, timeout=self.timeout)
            response.raise_for_status()
            
            feed = feedparser.parse(response.content)
            
            if feed.bozo:
                return None
            
            return {
                'title': feed.feed.get('title', ''),
                'description': feed.feed.get('description', ''),
                'language': feed.feed.get('language', ''),
                'updated': feed.feed.get('updated', ''),
                'entries_count': len(feed.entries),
                'feed_type': 'rss' if 'rss' in feed else 'atom',
                'site_url': feed.feed.get('link', ''),
            }
            
        except Exception:
            return None 