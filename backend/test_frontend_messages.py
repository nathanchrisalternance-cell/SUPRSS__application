#!/usr/bin/env python3
"""
Script de test pour vérifier l'API de messages
"""

import requests
import json

def test_messages_api():
    """Test complet de l'API de messages"""
    
    base_url = "http://localhost:8000/api/v1"
    conversation_id = "fcb403e1-2745-4b36-8172-15f640114f5f"
    
    print("🧪 Test de l'API de messages")
    print("=" * 50)
    
    # 1. Connexion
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
        user_id = token_data['user']['id']
        
        print(f"✅ Connecté avec succès")
        print(f"   User ID: {user_id}")
        print(f"   Token: {access_token[:50]}...")
        
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
        return
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # 2. Récupérer les conversations
    print("\n2. Récupération des conversations...")
    try:
        conv_response = requests.get(f"{base_url}/conversations/my_conversations/", headers=headers)
        conv_response.raise_for_status()
        
        conversations = conv_response.json()
        print(f"✅ {len(conversations)} conversations trouvées")
        
        for i, conv in enumerate(conversations):
            print(f"   {i}: {conv['id']} - {conv.get('name', 'Sans nom')}")
            
    except Exception as e:
        print(f"❌ Erreur récupération conversations: {e}")
        return
    
    # 3. Récupérer les messages
    print(f"\n3. Récupération des messages pour {conversation_id}...")
    try:
        messages_response = requests.get(
            f"{base_url}/messages/conversation_messages/?conversation_id={conversation_id}", 
            headers=headers
        )
        messages_response.raise_for_status()
        
        messages = messages_response.json()
        print(f"✅ {len(messages)} messages trouvés")
        
        for i, msg in enumerate(messages[-3:]):  # Afficher les 3 derniers messages
            print(f"   Message {i+1}: {msg['content'][:50]}... (par {msg['sender']['username']})")
            
    except Exception as e:
        print(f"❌ Erreur récupération messages: {e}")
        return
    
    # 4. Envoyer un message de test
    print(f"\n4. Envoi d'un message de test...")
    try:
        message_data = {
            "content": f"Test message from Python script - {json.dumps({'user_id': user_id, 'conversation_id': conversation_id})}",
            "conversation": conversation_id
        }
        
        send_response = requests.post(f"{base_url}/messages/", json=message_data, headers=headers)
        send_response.raise_for_status()
        
        new_message = send_response.json()
        print(f"✅ Message envoyé avec succès")
        print(f"   ID: {new_message['id']}")
        print(f"   Contenu: {new_message['content'][:50]}...")
        
    except Exception as e:
        print(f"❌ Erreur envoi message: {e}")
        return
    
    print("\n🎉 Tous les tests sont passés avec succès !")

if __name__ == "__main__":
    test_messages_api() 