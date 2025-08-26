#!/usr/bin/env python3
"""
Script de test simple pour les WebSockets de messagerie
"""

import asyncio
import websockets
import json
import uuid

# Configuration
WEBSOCKET_URL = "ws://localhost:8000/ws/chat/test-conversation/"
TEST_MESSAGE = "Hello WebSocket! 🚀"

async def test_websocket():
    """Test simple de connexion WebSocket"""
    print(f"🧪 Test de connexion WebSocket à: {WEBSOCKET_URL}")
    
    try:
        # Connexion WebSocket
        async with websockets.connect(WEBSOCKET_URL) as websocket:
            print("✅ WebSocket connecté avec succès!")
            
            # Envoyer un message de test
            test_data = {
                "type": "chat_message",
                "message": TEST_MESSAGE
            }
            
            print(f"📤 Envoi du message: {json.dumps(test_data, indent=2)}")
            await websocket.send(json.dumps(test_data))
            
            # Attendre une réponse
            print("⏳ Attente d'une réponse...")
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                print(f"📨 Réponse reçue: {response}")
                
                # Parser la réponse JSON
                try:
                    response_data = json.loads(response)
                    print(f"✅ Réponse JSON valide: {json.dumps(response_data, indent=2)}")
                except json.JSONDecodeError:
                    print("⚠️ Réponse reçue mais pas au format JSON")
                    
            except asyncio.TimeoutError:
                print("⏰ Aucune réponse reçue dans les 5 secondes")
            
            # Test de l'indicateur de frappe
            typing_data = {
                "type": "typing",
                "is_typing": True
            }
            
            print(f"⌨️ Envoi de l'indicateur de frappe: {json.dumps(typing_data, indent=2)}")
            await websocket.send(json.dumps(typing_data))
            
            # Attendre et arrêter l'indicateur
            await asyncio.sleep(2)
            
            typing_data["is_typing"] = False
            await websocket.send(json.dumps(typing_data))
            print("⌨️ Indicateur de frappe arrêté")
            
    except websockets.exceptions.InvalidURI:
        print("❌ URL WebSocket invalide")
    except websockets.exceptions.ConnectionClosed:
        print("❌ Connexion WebSocket fermée")
    except Exception as e:
        print(f"❌ Erreur: {e}")
    
    print("🏁 Test terminé")

if __name__ == "__main__":
    print("🚀 Démarrage du test WebSocket...")
    asyncio.run(test_websocket()) 