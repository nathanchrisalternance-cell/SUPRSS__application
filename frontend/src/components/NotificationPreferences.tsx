import React, { useState, useEffect } from 'react';
import { Bell, BellOff, Mail, Smartphone, Monitor, Save, RotateCcw } from 'lucide-react';
import api from '../api';

interface NotificationPreferencesProps {
  className?: string;
}

interface NotificationPreference {
  id: string;
  user: string;
  chat_notifications: boolean;
  system_notifications: boolean;
  alert_notifications: boolean;
  feed_update_notifications: boolean;
  collection_shared_notifications: boolean;
  article_recommended_notifications: boolean;
  user_mentioned_notifications: boolean;
  email_notifications: boolean;
  push_notifications: boolean;
  in_app_notifications: boolean;
  digest_frequency: 'immediate' | 'hourly' | 'daily' | 'weekly';
}

export const NotificationPreferences: React.FC<NotificationPreferencesProps> = ({ className = '' }) => {
  const [preferences, setPreferences] = useState<NotificationPreference | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // Charger les préférences
  const loadPreferences = async () => {
    if (!api) return;
    
    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch('/api/v1/notifications/preferences/my_preferences/', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json',
        },
      });
      
      if (!response.ok) {
        throw new Error('Erreur lors du chargement des préférences');
      }
      
      const data = await response.json();
      setPreferences(data);
    } catch (err: any) {
      setError(err.message || 'Erreur lors du chargement des préférences');
    } finally {
      setLoading(false);
    }
  };

  // Sauvegarder les préférences
  const savePreferences = async () => {
    if (!api || !preferences) return;
    
    try {
      setSaving(true);
      setError(null);
      
      const response = await fetch('/api/v1/notifications/preferences/update_preferences/', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(preferences),
      });
      
      if (!response.ok) {
        throw new Error('Erreur lors de la sauvegarde des préférences');
      }
      
      setSuccess('Préférences sauvegardées avec succès');
      setTimeout(() => setSuccess(null), 3000);
    } catch (err: any) {
      setError(err.message || 'Erreur lors de la sauvegarde des préférences');
    } finally {
      setSaving(false);
    }
  };

  // Réinitialiser aux valeurs par défaut
  const resetToDefaults = async () => {
    if (!api) return;
    
    try {
      setSaving(true);
      setError(null);
      
      const response = await fetch('/api/v1/notifications/preferences/reset_to_defaults/', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json',
        },
      });
      
      if (!response.ok) {
        throw new Error('Erreur lors de la réinitialisation des préférences');
      }
      
      const data = await response.json();
      setPreferences(data.preferences);
      setSuccess('Préférences réinitialisées aux valeurs par défaut');
      setTimeout(() => setSuccess(null), 3000);
    } catch (err: any) {
      setError(err.message || 'Erreur lors de la réinitialisation des préférences');
    } finally {
      setSaving(false);
    }
  };

  // Mettre à jour une préférence
  const updatePreference = (key: keyof NotificationPreference, value: any) => {
    if (preferences) {
      setPreferences({
        ...preferences,
        [key]: value
      });
    }
  };

  // Effet pour charger les préférences au montage
  useEffect(() => {
    loadPreferences();
  }, []);

  if (loading) {
    return (
      <div className={`p-6 ${className}`}>
        <div className="text-center py-8">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-2 text-gray-600">Chargement des préférences...</p>
        </div>
      </div>
    );
  }

  if (!preferences) {
    return (
      <div className={`p-6 ${className}`}>
        <div className="text-center py-8 text-red-600">
          <p>Impossible de charger les préférences</p>
          <button
            onClick={loadPreferences}
            className="mt-2 text-blue-600 hover:text-blue-800 underline"
          >
            Réessayer
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className={`space-y-6 ${className}`}>
      {/* Header */}
      <div className="border-b border-gray-200 pb-4">
        <h2 className="text-2xl font-bold text-gray-900">Préférences de notification</h2>
        <p className="text-gray-600 mt-1">
          Personnalisez vos préférences de notification pour contrôler ce que vous recevez et comment.
        </p>
      </div>

      {/* Messages d'état */}
      {error && (
        <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
          <p className="text-red-600">{error}</p>
        </div>
      )}

      {success && (
        <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
          <p className="text-green-600">{success}</p>
        </div>
      )}

      {/* Types de notifications */}
      <div className="space-y-6">
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Types de notifications</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="flex items-center space-x-3">
              <input
                type="checkbox"
                id="chat_notifications"
                checked={preferences.chat_notifications}
                onChange={(e) => updatePreference('chat_notifications', e.target.checked)}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
              <label htmlFor="chat_notifications" className="text-sm font-medium text-gray-700">
                Messages de chat
              </label>
            </div>

            <div className="flex items-center space-x-3">
              <input
                type="checkbox"
                id="system_notifications"
                checked={preferences.system_notifications}
                onChange={(e) => updatePreference('system_notifications', e.target.checked)}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
              <label htmlFor="system_notifications" className="text-sm font-medium text-gray-700">
                Notifications système
              </label>
            </div>

            <div className="flex items-center space-x-3">
              <input
                type="checkbox"
                id="alert_notifications"
                checked={preferences.alert_notifications}
                onChange={(e) => updatePreference('alert_notifications', e.target.checked)}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
              <label htmlFor="alert_notifications" className="text-sm font-medium text-gray-700">
                Alertes
              </label>
            </div>

            <div className="flex items-center space-x-3">
              <input
                type="checkbox"
                id="feed_update_notifications"
                checked={preferences.feed_update_notifications}
                onChange={(e) => updatePreference('feed_update_notifications', e.target.checked)}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
              <label htmlFor="feed_update_notifications" className="text-sm font-medium text-gray-700">
                Mises à jour de flux
              </label>
            </div>

            <div className="flex items-center space-x-3">
              <input
                type="checkbox"
                id="collection_shared_notifications"
                checked={preferences.collection_shared_notifications}
                onChange={(e) => updatePreference('collection_shared_notifications', e.target.checked)}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
              <label htmlFor="collection_shared_notifications" className="text-sm font-medium text-gray-700">
                Collections partagées
              </label>
            </div>

            <div className="flex items-center space-x-3">
              <input
                type="checkbox"
                id="article_recommended_notifications"
                checked={preferences.article_recommended_notifications}
                onChange={(e) => updatePreference('article_recommended_notifications', e.target.checked)}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
              <label htmlFor="article_recommended_notifications" className="text-sm font-medium text-gray-700">
                Articles recommandés
              </label>
            </div>

            <div className="flex items-center space-x-3">
              <input
                type="checkbox"
                id="user_mentioned_notifications"
                checked={preferences.user_mentioned_notifications}
                onChange={(e) => updatePreference('user_mentioned_notifications', e.target.checked)}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
              <label htmlFor="user_mentioned_notifications" className="text-sm font-medium text-gray-700">
                Mentions d'utilisateur
              </label>
            </div>
          </div>
        </div>

        {/* Méthodes de livraison */}
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Méthodes de livraison</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="flex items-center space-x-3">
              <input
                type="checkbox"
                id="email_notifications"
                checked={preferences.email_notifications}
                onChange={(e) => updatePreference('email_notifications', e.target.checked)}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
              <label htmlFor="email_notifications" className="text-sm font-medium text-gray-700 flex items-center space-x-2">
                <Mail size={16} />
                <span>Email</span>
              </label>
            </div>

            <div className="flex items-center space-x-3">
              <input
                type="checkbox"
                id="push_notifications"
                checked={preferences.push_notifications}
                onChange={(e) => updatePreference('push_notifications', e.target.checked)}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
              <label htmlFor="push_notifications" className="text-sm font-medium text-gray-700 flex items-center space-x-2">
                <Smartphone size={16} />
                <span>Push</span>
              </label>
            </div>

            <div className="flex items-center space-x-3">
              <input
                type="checkbox"
                id="in_app_notifications"
                checked={preferences.in_app_notifications}
                onChange={(e) => updatePreference('in_app_notifications', e.target.checked)}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
              <label htmlFor="in_app_notifications" className="text-sm font-medium text-gray-700 flex items-center space-x-2">
                <Monitor size={16} />
                <span>Dans l'app</span>
              </label>
            </div>
          </div>
        </div>

        {/* Fréquence de résumé */}
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Fréquence de résumé</h3>
          <div className="max-w-xs">
            <select
              value={preferences.digest_frequency}
              onChange={(e) => updatePreference('digest_frequency', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="immediate">Immédiat</option>
              <option value="hourly">Toutes les heures</option>
              <option value="daily">Quotidien</option>
              <option value="weekly">Hebdomadaire</option>
            </select>
            <p className="text-sm text-gray-500 mt-1">
              Détermine la fréquence d'envoi des résumés de notifications
            </p>
          </div>
        </div>
      </div>

      {/* Actions */}
      <div className="flex items-center justify-between pt-6 border-t border-gray-200">
        <button
          onClick={resetToDefaults}
          disabled={saving}
          className="px-4 py-2 text-gray-600 hover:text-gray-800 transition-colors flex items-center space-x-2 disabled:opacity-50"
        >
          <RotateCcw size={16} />
          <span>Réinitialiser aux valeurs par défaut</span>
        </button>

        <button
          onClick={savePreferences}
          disabled={saving}
          className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors flex items-center space-x-2"
        >
          <Save size={16} />
          <span>{saving ? 'Sauvegarde...' : 'Sauvegarder'}</span>
        </button>
      </div>
    </div>
  );
}; 