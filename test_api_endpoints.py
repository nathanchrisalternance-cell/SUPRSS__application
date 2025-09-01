#!/usr/bin/env python3
"""
Script de test pour vérifier que les endpoints de l'API sont accessibles
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_endpoint(url, method="GET", data=None):
    """Teste un endpoint de l'API"""
    try:
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        else:
            print(f"❌ Méthode {method} non supportée")
            return False
            
        if response.status_code == 200:
            print(f"✅ {method} {url} - Status: {response.status_code}")
            return True
        elif response.status_code == 401:
            print(f"🔒 {method} {url} - Status: {response.status_code} (Non authentifié - Normal)")
            return True
        elif response.status_code == 404:
            print(f"❌ {method} {url} - Status: {response.status_code} (Non trouvé)")
            return False
        else:
            print(f"⚠️  {method} {url} - Status: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"❌ {method} {url} - Impossible de se connecter au serveur")
        return False
    except Exception as e:
        print(f"❌ {method} {url} - Erreur: {e}")
        return False

def main():
    """Teste tous les endpoints"""
    print("🔍 Test des endpoints de l'API")
    print("=" * 50)
    
    endpoints = [
        # Endpoints de base
        f"{BASE_URL}/admin/",
        f"{BASE_URL}/api/v1/",
        
        # Endpoints de messagerie
        f"{BASE_URL}/api/v1/messaging/conversations/my_conversations/",
        f"{BASE_URL}/api/v1/messaging/conversations/",
        f"{BASE_URL}/api/v1/messaging/messages/",
        
        # Endpoints de notifications
        f"{BASE_URL}/api/v1/notifications/my_notifications/",
        f"{BASE_URL}/api/v1/notifications/unread_count/",
        f"{BASE_URL}/api/v1/notifications/",
        
        # Endpoints d'authentification
        f"{BASE_URL}/api/v1/auth/login/",
        f"{BASE_URL}/api/v1/auth/register/",
        
        # Endpoints d'utilisateurs
        f"{BASE_URL}/api/v1/accounts/profile/",
    ]
    
    success_count = 0
    total_count = len(endpoints)
    
    for endpoint in endpoints:
        if test_endpoint(endpoint):
            success_count += 1
        print()
    
    print("=" * 50)
    print(f"📊 Résultats: {success_count}/{total_count} endpoints accessibles")
    
    if success_count == total_count:
        print("🎉 Tous les endpoints sont accessibles !")
    else:
        print("⚠️  Certains endpoints ne sont pas accessibles")

if __name__ == "__main__":
    main() 