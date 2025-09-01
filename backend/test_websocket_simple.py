#!/usr/bin/env python3
"""
Script de test simple pour vérifier la connexion WebSocket
"""

import asyncio
import websockets
import json
import sys

async def test_websocket():
    """Test simple de connexion WebSocket"""
    
    # Token d'authentification (à remplacer par un token valide)
    token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzU2NzAyNjAxLCJpYXQiOjE3NTY2OTkwMDIsImp0aSI6ImZlYjI5MTc1ZGIwNDQ3YTdiOThiYmQyZDU5MTVkNGEwIiwidXNlcl9pZCI6IjMzYzA1MWZlLWU5YjctNDY1MC1iODIxLTA0NTJhZGE2ZTViOCJ9.fIT1DFK_Mb8z9joqOeXgug6QoG6DFaJmXhfXXgS4TDI"
    
    # URL WebSocket
    conversation_id = "fcb403e1-2745-4b36-8172-15f640114f5f"
    ws_url = f"ws://localhost:8000/ws/chat/{conversation_id}/?token={token}"
    
    print(f"🔌 Tentative de connexion à: {ws_url}")
    
    try:
        async with websockets.connect(ws_url) as websocket:
            print("✅ Connexion WebSocket établie avec succès!")
            
            # Envoyer un message de test
            test_message = {
                "type": "chat_message",
                "message": "Test message from script",
                "conversation_id": conversation_id
            }
            
            await websocket.send(json.dumps(test_message))
            print("📤 Message envoyé avec succès")
            
            # Attendre une réponse
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                print(f"📥 Réponse reçue: {response}")
            except asyncio.TimeoutError:
                print("⏰ Aucune réponse reçue dans les 5 secondes")
            
            print("🔌 Fermeture de la connexion...")
            
    except websockets.exceptions.InvalidURI as e:
        print(f"❌ Erreur d'URI invalide: {e}")
    except websockets.exceptions.InvalidHandshake as e:
        print(f"❌ Erreur de handshake: {e}")
    except websockets.exceptions.ConnectionClosed as e:
        print(f"❌ Connexion fermée: {e}")
    except Exception as e:
        print(f"❌ Erreur inattendue: {e}")
        print(f"Type d'erreur: {type(e).__name__}")

if __name__ == "__main__":
    print("🧪 Test de connexion WebSocket")
    print("=" * 50)
    
    asyncio.run(test_websocket())
    
    print("=" * 50)
    print("✅ Test terminé") 