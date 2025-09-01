import jwt
from django.conf import settings
from django.contrib.auth import get_user_model
from channels.middleware import BaseMiddleware
from channels.db import database_sync_to_async
from urllib.parse import parse_qs

User = get_user_model()


class JWTAuthMiddleware(BaseMiddleware):
    """
    Middleware pour authentifier les WebSockets avec JWT
    """
    
    async def __call__(self, scope, receive, send):
        # Extraire le token depuis les paramètres de requête
        query_string = scope.get('query_string', b'').decode()
        query_params = parse_qs(query_string)
        
        # Récupérer le token depuis les paramètres
        token = query_params.get('token', [None])[0]
        
        if token:
            # Authentifier l'utilisateur avec le token JWT
            user = await self.get_user_from_token(token)
            if user:
                scope['user'] = user
            else:
                scope['user'] = None
        else:
            scope['user'] = None
        
        return await super().__call__(scope, receive, send)
    
    @database_sync_to_async
    def get_user_from_token(self, token):
        """
        Valider le token JWT et récupérer l'utilisateur
        """
        try:
            # Décoder le token JWT
            payload = jwt.decode(
                token, 
                settings.SECRET_KEY, 
                algorithms=['HS256']
            )
            
            # Récupérer l'utilisateur
            user_id = payload.get('user_id')
            if user_id:
                return User.objects.get(id=user_id)
                
        except jwt.ExpiredSignatureError:
            print("Token JWT expiré")
        except jwt.InvalidTokenError:
            print("Token JWT invalide")
        except User.DoesNotExist:
            print("Utilisateur non trouvé")
        except Exception as e:
            print(f"Erreur d'authentification JWT: {e}")
        
        return None 