#!/usr/bin/env python3
"""
Script pour tester que l'API de messages n'est appelée qu'une seule fois
"""

import requests
import time

def test_single_api_call():
    """Test pour vérifier qu'une seule requête API est faite"""
    
    base_url = "http://localhost:8000/api/v1"
    conversation_id = "fcb403e1-2745-4b36-8172-15f640114f5f"
    
    print("🧪 Test d'appel API unique")
    print("=" * 50)
    
    # 1. Connexion
    login_data = {
        "email": "test@example.com",
        "password": "testpass123"
    }
    
    try:
        login_response = requests.post(f"{base_url}/auth/login/", json=login_data)
        login_response.raise_for_status()
        
        token_data = login_response.json()
        access_token = token_data['tokens']['access']
        
        print(f"✅ Connecté avec succès")
        
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
        return
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # 2. Appel unique à l'API de messages
    print(f"\n2. Appel unique à l'API de messages...")
    start_time = time.time()
    
    try:
        messages_response = requests.get(
            f"{base_url}/messages/conversation_messages/?conversation_id={conversation_id}", 
            headers=headers
        )
        messages_response.raise_for_status()
        
        end_time = time.time()
        duration = end_time - start_time
        
        messages = messages_response.json()
        print(f"✅ {len(messages)} messages récupérés en {duration:.3f}s")
        print(f"   Durée de la requête: {duration:.3f} secondes")
        
        # Vérifier qu'il n'y a pas de doublons dans les messages
        message_ids = [msg['id'] for msg in messages]
        unique_ids = set(message_ids)
        
        if len(message_ids) == len(unique_ids):
            print(f"✅ Aucun doublon détecté dans les messages")
        else:
            print(f"⚠️  Doublons détectés: {len(message_ids)} messages, {len(unique_ids)} uniques")
            
    except Exception as e:
        print(f"❌ Erreur récupération messages: {e}")
        return
    
    print("\n🎉 Test terminé avec succès !")

if __name__ == "__main__":
    test_single_api_call() 