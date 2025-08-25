import requests
import feedparser
from datetime import datetime
from dateutil import parser as date_parser
from django.utils import timezone
from django.core.exceptions import ValidationError
from bs4 import BeautifulSoup
import re


class FeedParser:
    """Service pour parser les flux RSS et extraire les articles"""
    
    def __init__(self, timeout=30):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'SUPRSS/1.0 (Feed Parser)'
        })
    
    def parse_feed(self, feed_url, etag=None, last_modified=None):
        """Parser un flux RSS et retourner les articles"""
        try:
            # Headers pour la gestion du cache
            headers = {}
            if etag:
                headers['If-None-Match'] = etag
            if last_modified:
                headers['If-Modified-Since'] = last_modified
            
            # Récupérer le flux
            response = self.session.get(feed_url, headers=headers, timeout=self.timeout)
            
            # Si pas de modification (304 Not Modified)
            if response.status_code == 304:
                return {
                    'status': 'not_modified',
                    'articles': [],
                    'etag': etag,
                    'last_modified': last_modified
                }
            
            response.raise_for_status()
            
            # Parser le contenu
            feed = feedparser.parse(response.content)
            
            if feed.bozo:
                raise ValidationError("Le contenu n'est pas un flux RSS valide.")
            
            # Extraire les métadonnées du flux
            feed_metadata = self._extract_feed_metadata(feed)
            
            # Extraire les articles
            articles = []
            for entry in feed.entries:
                article = self._extract_article_data(entry)
                if article:
                    articles.append(article)
            
            # Mettre à jour les métadonnées avec les headers de réponse
            new_etag = response.headers.get('ETag', etag)
            new_last_modified = response.headers.get('Last-Modified', last_modified)
            
            return {
                'status': 'success',
                'feed_metadata': feed_metadata,
                'articles': articles,
                'etag': new_etag,
                'last_modified': new_last_modified,
                'total_entries': len(feed.entries),
                'parsed_entries': len(articles)
            }
            
        except requests.RequestException as e:
            raise ValidationError(f"Erreur lors de la récupération du flux: {str(e)}")
        except Exception as e:
            raise ValidationError(f"Erreur lors du parsing du flux: {str(e)}")
    
    def _extract_feed_metadata(self, feed):
        """Extraire les métadonnées du flux"""
        return {
            'title': feed.feed.get('title', ''),
            'description': feed.feed.get('description', ''),
            'language': feed.feed.get('language', ''),
            'updated': self._parse_date(feed.feed.get('updated')),
            'site_url': feed.feed.get('link', ''),
            'feed_type': 'rss' if 'rss' in feed else 'atom',
            'generator': feed.feed.get('generator', ''),
            'rights': feed.feed.get('rights', ''),
        }
    
    def _extract_article_data(self, entry):
        """Extraire les données d'un article depuis une entrée RSS"""
        try:
            # Identifiant unique
            article_id = entry.get('id') or entry.get('guid') or entry.get('link')
            if not article_id:
                return None
            
            # Titre
            title = entry.get('title', '')
            if not title:
                return None
            
            # URL de l'article
            link = entry.get('link', '')
            
            # Description/contenu
            description = entry.get('description', '')
            content = entry.get('content', [{}])[0].get('value', '') if entry.get('content') else ''
            
            # Utiliser le contenu si disponible, sinon la description
            body = content or description
            
            # Nettoyer le HTML
            clean_body = self._clean_html(body)
            
            # Auteur
            author = entry.get('author', '')
            
            # Date de publication
            published_date = self._parse_date(
                entry.get('published') or 
                entry.get('updated') or 
                entry.get('pubDate')
            )
            
            # Catégories/tags
            categories = []
            if entry.get('tags'):
                categories = [tag.get('term', '') for tag in entry.get('tags', [])]
            elif entry.get('category'):
                categories = [entry.get('category')]
            
            # Métadonnées supplémentaires
            metadata = {
                'comments_url': entry.get('comments', ''),
                'enclosures': entry.get('enclosures', []),
                'source': entry.get('source', {}),
            }
            
            return {
                'id': article_id,
                'title': title,
                'link': link,
                'body': clean_body,
                'author': author,
                'published_date': published_date,
                'categories': categories,
                'metadata': metadata,
            }
            
        except Exception as e:
            # Logger l'erreur mais continuer avec les autres articles
            print(f"Erreur lors de l'extraction de l'article: {str(e)}")
            return None
    
    def _parse_date(self, date_string):
        """Parser une date depuis une chaîne"""
        if not date_string:
            return None
        
        try:
            # Essayer de parser avec dateutil
            parsed_date = date_parser.parse(date_string)
            if parsed_date.tzinfo is None:
                # Si pas de timezone, supposer UTC
                parsed_date = timezone.make_aware(parsed_date, timezone.utc)
            return parsed_date
        except Exception:
            try:
                # Fallback avec datetime
                parsed_date = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
                if parsed_date.tzinfo is None:
                    parsed_date = timezone.make_aware(parsed_date, timezone.utc)
                return parsed_date
            except Exception:
                return None
    
    def _clean_html(self, html_content):
        """Nettoyer le contenu HTML"""
        if not html_content:
            return ''
        
        try:
            # Parser avec BeautifulSoup
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Supprimer les scripts et styles
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Supprimer les commentaires
            for comment in soup.findAll(text=lambda text: isinstance(text, str) and '<!--' in text):
                comment.extract()
            
            # Nettoyer les attributs dangereux
            for tag in soup.find_all(True):
                # Supprimer les attributs dangereux
                dangerous_attrs = ['onclick', 'onload', 'onerror', 'onmouseover']
                for attr in dangerous_attrs:
                    if tag.has_attr(attr):
                        del tag[attr]
                
                # Nettoyer les URLs dans les attributs
                for attr in ['href', 'src']:
                    if tag.has_attr(attr):
                        url = tag[attr]
                        if url and not url.startswith(('http://', 'https://', 'mailto:', 'tel:')):
                            # Convertir les URLs relatives en absolues si possible
                            pass
            
            # Retourner le HTML nettoyé
            return str(soup)
            
        except Exception:
            # En cas d'erreur, retourner le contenu original
            return html_content
    
    def extract_text_from_html(self, html_content, max_length=None):
        """Extraire le texte pur depuis du HTML"""
        if not html_content:
            return ''
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            text = soup.get_text()
            
            # Nettoyer les espaces multiples
            text = re.sub(r'\s+', ' ', text).strip()
            
            # Limiter la longueur si demandé
            if max_length and len(text) > max_length:
                text = text[:max_length] + '...'
            
            return text
            
        except Exception:
            return html_content 