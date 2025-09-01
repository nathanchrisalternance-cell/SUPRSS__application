import React, { useState } from 'react';
import { Bell, Send, Trash2 } from 'lucide-react';

interface TestNotificationsProps {
  className?: string;
}

export const TestNotifications: React.FC<TestNotificationsProps> = ({ className = '' }) => {
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');

  const sendTestNotification = async () => {
    setLoading(true);
    
    try {
      const token = localStorage.getItem('access_token');
      if (!token) {
        setMessage('Erreur: Token d\'authentification non trouvé');
        return;
      }

      const response = await fetch('http://localhost:8000/api/v1/notifications/services/send_notification/', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          user_id: '1', // ID de l'utilisateur test
          title: 'Test de notification',
          message: 'Ceci est une notification de test envoyée depuis le frontend',
          notification_type: 'system',
          data: {
            test: true,
            timestamp: new Date().toISOString()
          }
        }),
      });

      if (response.ok) {
        const data = await response.json();
        setMessage(`Notification envoyée avec succès! ID: ${data.notification.id}`);
      } else {
        const errorData = await response.json();
        setMessage(`Erreur: ${errorData.error || 'Erreur inconnue'}`);
      }
    } catch (error: any) {
      setMessage(`Erreur: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const clearMessage = () => {
    setMessage('');
  };

  return (
    <div className={`p-6 bg-white rounded-lg border border-gray-200 ${className}`}>
      <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center space-x-2">
        <Bell size={20} />
        <span>Test des notifications</span>
      </h3>
      
      <div className="space-y-4">
        <p className="text-sm text-gray-600">
          Testez l'envoi de notifications depuis le frontend vers le backend.
        </p>
        
        <button
          onClick={sendTestNotification}
          disabled={loading}
          className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors flex items-center space-x-2"
        >
          <Send size={16} />
          <span>{loading ? 'Envoi...' : 'Envoyer une notification de test'}</span>
        </button>
        
        {message && (
          <div className="p-3 bg-gray-50 border border-gray-200 rounded-lg">
            <div className="flex items-center justify-between">
              <p className="text-sm text-gray-700">{message}</p>
              <button
                onClick={clearMessage}
                className="p-1 hover:bg-gray-200 rounded transition-colors"
              >
                <Trash2 size={14} className="text-gray-500" />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}; 