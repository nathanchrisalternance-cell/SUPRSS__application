#!/usr/bin/env python3
"""
Script de test pour vérifier l'envoi de messages
"""

import requests
import json

def test_message_send():
    """Test d'envoi de message via l'API"""
    
    # Configuration
    base_url = "http://localhost:8000/api/v1"
    conversation_id = "fcb403e1-2745-4b36-8172-15f640114f5f"
    
    print("🧪 Test d'envoi de message")
    print("=" * 50)
    
    # 1. Connexion pour obtenir un token
    print("1. Connexion...")
    login_data = {
        "email": "test@example.com",
        "password": "testpass123"
    }
    
    try:
        login_response = requests.post(f"{base_url}/auth/login/", json=login_data)
        login_response.raise_for_status()
        
        token_data = login_response.json()
        access_token = token_data['tokens']['access']
        print("✅ Connexion réussie")
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Erreur de connexion: {e}")
        return
    
    # 2. Envoyer un message
    print("\n2. Envoi de message...")
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    message_data = {
        "conversation": conversation_id,
        "content": "Test message from script - " + str(__import__('datetime').datetime.now())
    }
    
    try:
        message_response = requests.post(f"{base_url}/messages/", json=message_data, headers=headers)
        message_response.raise_for_status()
        
        message_result = message_response.json()
        print("✅ Message envoyé avec succès!")
        print(f"   ID: {message_result.get('id', 'N/A')}")
        print(f"   Contenu: {message_result.get('content', 'N/A')}")
        print(f"   Conversation: {message_result.get('conversation', 'N/A')}")
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Erreur d'envoi de message: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"   Réponse: {e.response.text}")
        return
    
    # 3. Récupérer les messages de la conversation
    print("\n3. Récupération des messages...")
    try:
        messages_response = requests.get(
            f"{base_url}/messages/conversation_messages/?conversation_id={conversation_id}",
            headers=headers
        )
        messages_response.raise_for_status()
        
        messages = messages_response.json()
        print(f"✅ {len(messages)} messages récupérés")
        
        # Afficher les 3 derniers messages
        for i, msg in enumerate(messages[-3:], 1):
            print(f"   Message {i}: {msg.get('content', 'N/A')[:50]}...")
            print(f"     Expéditeur: {msg.get('sender', {}).get('username', 'N/A')}")
            print(f"     Date: {msg.get('created_at', 'N/A')}")
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Erreur de récupération des messages: {e}")
        return
    
    print("\n" + "=" * 50)
    print("✅ Test terminé avec succès!")

if __name__ == "__main__":
    test_message_send() 