import React, { useState, useEffect } from 'react';
import { User, Mail, Lock, Bell, Trash2, Github, Sun, Moon, Type, Globe, Clock, Image, Layout, Cog, Eye, EyeOff } from 'lucide-react';

export default function ProfileSettings() {
  const [activeTab, setActiveTab] = useState('profile');
  const [showPassword, setShowPassword] = useState(false);
  const [connectedAccounts, setConnectedAccounts] = useState({
    google: true,
    github: false,
    microsoft: true
  });
  const [userPreferences, setUserPreferences] = useState({
    email_notification: true,
    push_notification: false,
    digest_frequency: 'none',
    auto_mark_read: false,
    show_image: true,
    compact_view: false,
    theme: 'light',
    font_size: 'medium',
    language: 'fr',
    time_zone: 'Europe/Paris'
  });

  const [profileData, setProfileData] = useState({
    firstName: 'John',
    lastName: 'Doe',
    email: 'john.doe@example.com',
    phone: '202 555 0191',
    description: 'Thermoselection',
    address: 'Address',
    state: 'California',
    zipCode: '213456',
    country: 'Select',
    language: 'fr',
    time_zone: 'Europe/Paris'
  });

  // Charger les préférences depuis l'API au montage
  useEffect(() => {
    const fetchPreferences = async () => {
      try {
        const response = await fetch('/api/user/preferences', {
          method: 'GET',
          headers: { 'Content-Type': 'application/json' }
        });
        if (response.ok) {
          const data = await response.json();
          setUserPreferences({
            email_notification: data.email_notification ?? true,
            push_notification: data.push_notification ?? false,
            digest_frequency: data.digest_frequency ?? 'none',
            auto_mark_read: data.auto_mark_read ?? false,
            show_image: data.show_image ?? true,
            compact_view: data.compact_view ?? false,
            theme: data.theme ?? 'light',
            font_size: data.font_size ?? 'medium',
            language: data.language ?? 'fr',
            time_zone: data.time_zone ?? 'Europe/Paris'
          });
        }
      } catch (error) {
        console.error('Erreur lors du chargement des préférences:', error);
      }
    };
    fetchPreferences();
  }, []);

  // Appliquer le thème
  useEffect(() => {
    const root = document.documentElement;
    if (userPreferences.theme === 'dark') {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
  }, [userPreferences.theme]);

  // Appliquer la taille de police
  useEffect(() => {
    const root = document.documentElement;
    root.classList.remove('text-sm', 'text-base', 'text-lg');
    if (userPreferences.font_size === 'small') root.classList.add('text-sm');
    else if (userPreferences.font_size === 'large') root.classList.add('text-lg');
    else root.classList.add('text-base');
  }, [userPreferences.font_size]);

  // Appliquer le mode compact
  useEffect(() => {
    const root = document.documentElement;
    if (userPreferences.compact_view) {
      root.classList.add('compact-view');
    } else {
      root.classList.remove('compact-view');
    }
  }, [userPreferences.compact_view]);

  // Appliquer l'affichage des images
  useEffect(() => {
    const root = document.documentElement;
    if (!userPreferences.show_image) {
      root.classList.add('no-images');
    } else {
      root.classList.remove('no-images');
    }
  }, [userPreferences.show_image]);

  // Sauvegarder les préférences
  const savePreferences = async () => {
    try {
      const response = await fetch('/api/user/preferences', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(userPreferences)
      });
      if (!response.ok) {
        throw new Error('Échec de la sauvegarde des préférences');
      }
    } catch (error) {
      console.error('Erreur lors de la sauvegarde des préférences:', error);
    }
  };

  const handleInputChange = (field, value) => {
    setProfileData(prev => ({ ...prev, [field]: value }));
  };

  const handlePreferenceChange = (field, value) => {
    setUserPreferences(prev => ({ ...prev, [field]: value }));
  };

  const toggleAccount = (account) => {
    setConnectedAccounts(prev => ({
      ...prev,
      [account]: !prev[account]
    }));
  };

  const tabs = [
    { id: 'profile', label: 'Profil', icon: User },
    { id: 'accounts', label: 'Comptes Connectés', icon: Cog },
    { id: 'notifications', label: 'Notifications', icon: Bell },
    { id: 'display-preferences', label: 'Préférences d\'Affichage', icon: Type }
  ];

  return (
    <div className="min-h-screen py-1 dark:text-white">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="bg-white rounded-xl shadow-sm p-6 mb-8 dark:bg-gray-900 dark:border-gray-800">
          <div className="flex items-center justify-between space-x-4">
            <div>
              <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Paramètres du Profil</h1>
              <p className="text-gray-600 dark:text-gray-300">Gérez vos informations personnelles et préférences</p>
            </div>
            <button
              onClick={() => handlePreferenceChange('theme', userPreferences.theme === 'dark' ? 'light' : 'dark')}
              className="p-2 rounded-full hover:bg-gray-100 dark:hover:bg-gray-800"
              aria-label="Basculer le thème"
            >
              {userPreferences.theme === 'dark' ? <Sun className="w-5 h-5 text-yellow-400" /> : <Moon className="w-5 h-5 text-gray-600 dark:text-gray-300" />}
            </button>
          </div>
        </div>

        {/* Navigation */}
        <div className="bg-white rounded-xl shadow-sm p-4 mb-8 dark:bg-gray-900 dark:border-gray-800">
          <nav className="flex flex-col sm:flex-row sm:space-x-2 space-y-2 sm:space-y-0 overflow-x-auto">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-colors w-full sm:w-auto ${
                    activeTab === tab.id
                      ? 'bg-blue-50 text-blue-700 border-b-2 border-blue-700 dark:bg-blue-900/30 dark:text-blue-300 dark:border-blue-500'
                      : 'text-gray-700 hover:bg-gray-50 dark:text-gray-300 dark:hover:bg-gray-800'
                  }`}
                >
                  <Icon className="w-5 h-5" />
                  <span className="font-medium text-sm">{tab.label}</span>
                </button>
              );
            })}
          </nav>
        </div>

        {/* Main Content */}
        <div className="bg-white rounded-xl shadow-sm p-6 dark:bg-gray-900 dark:border-gray-800">
          {/* Section Profil */}
          {activeTab === 'profile' && (
            <div className="space-y-6">
              <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-6">Informations Personnelles</h2>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Nom</label>
                  <input
                    type="text"
                    value={profileData.lastName}
                    onChange={(e) => handleInputChange('lastName', e.target.value)}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-700 focus:border-transparent dark:bg-gray-800 dark:border-gray-700 dark:text-white"
                    aria-label="Nom"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Email</label>
                  <input
                    type="email"
                    value={profileData.email}
                    onChange={(e) => handleInputChange('email', e.target.value)}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-700 focus:border-transparent dark:bg-gray-800 dark:border-gray-700 dark:text-white"
                    aria-label="Email"
                  />
                </div>

                <div className="md:col-span-2">
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Adresse</label>
                  <input
                    type="text"
                    value={profileData.address}
                    onChange={(e) => handleInputChange('address', e.target.value)}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-700 focus:border-transparent dark:bg-gray-800 dark:border-gray-700 dark:text-white"
                    aria-label="Adresse"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Langue</label>
                  <select
                    value={userPreferences.language}
                    onChange={(e) => handlePreferenceChange('language', e.target.value)}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-700 focus:border-transparent dark:bg-gray-800 dark:border-gray-700 dark:text-white"
                    aria-label="Langue"
                  >
                    <option value="fr">Français</option>
                    <option value="en">English</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Fuseau horaire</label>
                  <select
                    value={userPreferences.time_zone}
                    onChange={(e) => handlePreferenceChange('time_zone', e.target.value)}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-700 focus:border-transparent dark:bg-gray-800 dark:border-gray-700 dark:text-white"
                    aria-label="Fuseau horaire"
                  >
                    <option value="Europe/Paris">Europe/Paris</option>
                    <option value="America/New_York">America/New_York</option>
                    <option value="Asia/Tokyo">Asia/Tokyo</option>
                    <option value="UTC">UTC</option>
                  </select>
                </div>
              </div>

              {/* Sécurité */}
              <div className="mt-8">
                <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-6">Sécurité</h2>
                
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Mot de passe actuel</label>
                    <div className="relative">
                      <input
                        type={showPassword ? 'text' : 'password'}
                        className="w-full px-4 py-2 pr-10 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-700 focus:border-transparent dark:bg-gray-800 dark:border-gray-700 dark:text-white"
                        placeholder="••••••••"
                        aria-label="Mot de passe actuel"
                      />
                      <button
                        type="button"
                        onClick={() => setShowPassword(!showPassword)}
                        className="absolute inset-y-0 right-0 pr-3 flex items-center"
                        aria-label={showPassword ? 'Masquer le mot de passe' : 'Afficher le mot de passe'}
                      >
                        {showPassword ? <EyeOff className="w-5 h-5 text-gray-400 dark:text-gray-300" /> : <Eye className="w-5 h-5 text-gray-400 dark:text-gray-300" />}
                      </button>
                    </div>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Nouveau mot de passe</label>
                    <input
                      type="password"
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-700 focus:border-transparent dark:bg-gray-800 dark:border-gray-700 dark:text-white"
                      placeholder="••••••••"
                      aria-label="Nouveau mot de passe"
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Confirmer le mot de passe</label>
                    <input
                      type="password"
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-700 focus:border-transparent dark:bg-gray-800 dark:border-gray-700 dark:text-white"
                      placeholder="••••••••"
                      aria-label="Confirmer le mot de passe"
                    />
                  </div>
                </div>
              </div>

              {/* Actions */}
              <div className="flex justify-end space-x-4 mt-6">
                <button className="px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors dark:border-gray-700 dark:text-gray-300 dark:hover:bg-gray-800">
                  Annuler
                </button>
                <button
                  onClick={savePreferences}
                  className="px-6 py-2 bg-blue-700 text-white rounded-lg hover:bg-blue-800 transition-colors dark:bg-blue-600 dark:hover:bg-blue-700"
                >
                  Sauvegarder
                </button>
              </div>

              {/* Suppression */}
              <div className="border-l-4 border-red-500 mt-8">
                <div className="bg-red-50 border border-red-200 rounded-lg p-6 dark:bg-red-900/20 dark:border-red-800">
                  <div className="flex items-start space-x-3">
                    <Trash2 className="w-6 h-6 text-red-600 flex-shrink-0 mt-1" />
                    <div className="flex-1">
                      <h3 className="font-medium text-red-900 dark:text-red-300 mb-2">Supprimer le compte</h3>
                      <p className="text-red-700 dark:text-red-300 mb-4">
                        Êtes-vous sûr de vouloir supprimer votre compte ? Cette action est irréversible. 
                        Toutes vos données seront définitivement supprimées.
                      </p>
                      
                      <div className="mb-4">
                        <label className="flex items-center space-x-2">
                          <input type="checkbox" className="rounded border-red-300 text-red-600 focus:ring-red-500 dark:border-red-700 dark:focus:ring-red-400" aria-label="Confirmer la suppression du compte" />
                          <span className="text-sm text-red-700 dark:text-red-300">Je confirme la désactivation de mon compte</span>
                        </label>
                      </div>
                      
                      <button className="bg-red-600 hover:bg-red-700 text-white px-6 py-2 rounded-lg transition-colors dark:bg-red-500 dark:hover:bg-red-600">
                        Supprimer le compte
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Section Comptes Connectés */}
          {activeTab === 'accounts' && (
            <div className="space-y-6">
              <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-6">Comptes Connectés</h2>

              <div className="space-y-4">
                {/* Google */}
                <div className="flex items-center justify-between p-4 border rounded-lg dark:border-gray-700">
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 rounded-full flex items-center justify-center bg-white border dark:border-gray-700">
                      <svg className="w-6 h-6" viewBox="0 0 48 48" aria-label="Logo Google">
                        <path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.13 2.46 29.91 0 24 0 14.65 0 6.59 5.45 2.69 13.36l7.98 6.2C12.32 13.53 17.74 9.5 24 9.5z"/>
                        <path fill="#4285F4" d="M46.08 24.55c0-1.56-.14-3.06-.39-4.5H24v8.52h12.42c-.54 2.76-2.14 5.1-4.53 6.68l7.1 5.52c4.15-3.82 7.09-9.44 7.09-16.22z"/>
                        <path fill="#FBBC05" d="M10.67 28.56a14.5 14.5 0 010-9.12l-7.98-6.2A23.97 23.97 0 000 24c0 3.87.93 7.52 2.69 10.76l7.98-6.2z"/>
                        <path fill="#34A853" d="M24 48c6.48 0 11.91-2.13 15.88-5.8l-7.1-5.52c-2.02 1.36-4.62 2.17-8.78 2.17-6.26 0-11.68-4.03-13.33-9.64l-7.98 6.2C6.59 42.55 14.65 48 24 48z"/>
                      </svg>
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-900 dark:text-white">Google</h3>
                      <p className="text-sm text-gray-500 dark:text-gray-400">john.doe@gmail.com</p>
                    </div>
                  </div>
                  <button
                    onClick={() => toggleAccount('google')}
                    className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
                      connectedAccounts.google ? 'bg-blue-700 dark:bg-blue-600' : 'bg-gray-200 dark:bg-gray-700'
                    }`}
                    aria-label={connectedAccounts.google ? 'Déconnecter le compte Google' : 'Connecter le compte Google'}
                  >
                    <span
                      className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                        connectedAccounts.google ? 'translate-x-6' : 'translate-x-1'
                      }`}
                    />
                  </button>
                </div>

                {/* GitHub */}
                <div className="flex items-center justify-between p-4 border rounded-lg dark:border-gray-700">
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-gray-900 rounded-full flex items-center justify-center dark:bg-gray-800">
                      <Github className="w-5 h-5 text-white" aria-label="Logo GitHub" />
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-900 dark:text-white">GitHub</h3>
                      <p className="text-sm text-gray-500 dark:text-gray-400">johndoe</p>
                    </div>
                  </div>
                  <button
                    onClick={() => toggleAccount('github')}
                    className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
                      connectedAccounts.github ? 'bg-blue-700 dark:bg-blue-600' : 'bg-gray-200 dark:bg-gray-700'
                    }`}
                    aria-label={connectedAccounts.github ? 'Déconnecter le compte GitHub' : 'Connecter le compte GitHub'}
                  >
                    <span
                      className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                        connectedAccounts.github ? 'translate-x-6' : 'translate-x-1'
                      }`}
                    />
                  </button>
                </div>

                {/* Microsoft */}
                <div className="flex items-center justify-between p-4 border rounded-lg dark:border-gray-700">
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-white border rounded-full flex items-center justify-center dark:border-gray-700">
                      <svg className="w-6 h-6" viewBox="0 0 24 24" aria-label="Logo Microsoft">
                        <path fill="#F25022" d="M1 1h10v10H1z"/>
                        <path fill="#7FBA00" d="M13 1h10v10H13z"/>
                        <path fill="#00A4EF" d="M1 13h10v10H1z"/>
                        <path fill="#FFB900" d="M13 13h10v10H13z"/>
                      </svg>
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-900 dark:text-white">Microsoft</h3>
                      <p className="text-sm text-gray-500 dark:text-gray-400">john.doe@outlook.com</p>
                    </div>
                  </div>
                  <button
                    onClick={() => toggleAccount('microsoft')}
                    className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
                      connectedAccounts.microsoft ? 'bg-blue-700 dark:bg-blue-600' : 'bg-gray-200 dark:bg-gray-700'
                    }`}
                    aria-label={connectedAccounts.microsoft ? 'Déconnecter le compte Microsoft' : 'Connecter le compte Microsoft'}
                  >
                    <span
                      className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                        connectedAccounts.microsoft ? 'translate-x-6' : 'translate-x-1'
                      }`}
                    />
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* Section Notifications */}
          {activeTab === 'notifications' && (
            <div className="space-y-6">
              <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-6">Préférences de Notification</h2>
              
              <div className="space-y-6">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-medium text-gray-900 dark:text-white">Notifications par email</h3>
                    <p className="text-sm text-gray-500 dark:text-gray-400">Recevoir des notifications par email</p>
                  </div>
                  <button
                    onClick={() => handlePreferenceChange('email_notification', !userPreferences.email_notification)}
                    className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
                      userPreferences.email_notification ? 'bg-blue-700 dark:bg-blue-600' : 'bg-gray-200 dark:bg-gray-700'
                    }`}
                    aria-label={userPreferences.email_notification ? 'Désactiver les notifications par email' : 'Activer les notifications par email'}
                  >
                    <span
                      className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                        userPreferences.email_notification ? 'translate-x-6' : 'translate-x-1'
                      }`}
                    />
                  </button>
                </div>

                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-medium text-gray-900 dark:text-white">Notifications push</h3>
                    <p className="text-sm text-gray-500 dark:text-gray-400">Recevoir des notifications push sur vos appareils</p>
                  </div>
                  <button
                    onClick={() => handlePreferenceChange('push_notification', !userPreferences.push_notification)}
                    className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
                      userPreferences.push_notification ? 'bg-blue-700 dark:bg-blue-600' : 'bg-gray-200 dark:bg-gray-700'
                    }`}
                    aria-label={userPreferences.push_notification ? 'Désactiver les notifications push' : 'Activer les notifications push'}
                  >
                    <span
                      className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                        userPreferences.push_notification ? 'translate-x-6' : 'translate-x-1'
                      }`}
                    />
                  </button>
                </div>

                <div>
                  <label htmlFor="digest-frequency" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Fréquence des résumés</label>
                  <select
                    id="digest-frequency"
                    value={userPreferences.digest_frequency}
                    onChange={(e) => handlePreferenceChange('digest_frequency', e.target.value)}
                    className="w-full max-w-md px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-700 focus:border-transparent dark:bg-gray-800 dark:border-gray-700 dark:text-white"
                    aria-label="Sélectionner la fréquence des résumés"
                  >
                    <option value="none">Aucun</option>
                    <option value="daily">Quotidien</option>
                    <option value="weekly">Hebdomadaire</option>
                    <option value="monthly">Mensuel</option>
                  </select>
                  <p className="mt-2 text-sm text-gray-500 dark:text-gray-400">Recevoir un résumé périodique des nouveaux articles par email.</p>
                </div>
              </div>

              <div className="flex justify-end space-x-4 mt-6">
                <button
                  className="px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors dark:border-gray-700 dark:text-gray-300 dark:hover:bg-gray-800"
                  aria-label="Annuler les modifications des notifications"
                >
                  Annuler
                </button>
                <button
                  onClick={savePreferences}
                  className="px-6 py-2 bg-blue-700 text-white rounded-lg hover:bg-blue-800 transition-colors dark:bg-blue-600 dark:hover:bg-blue-700"
                  aria-label="Sauvegarder les préférences de notification"
                >
                  Sauvegarder
                </button>
              </div>
            </div>
          )}

          {/* Section Préférences d'Affichage */}
          {activeTab === 'display-preferences' && (
            <div className="space-y-6">
              <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-6">Préférences d'Affichage</h2>
              
              <div className="space-y-6">
                <div>
                  <label htmlFor="font-size" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Taille du texte</label>
                  <select
                    id="font-size"
                    value={userPreferences.font_size}
                    onChange={(e) => handlePreferenceChange('font_size', e.target.value)}
                    className="w-full max-w-md px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-700 focus:border-transparent dark:bg-gray-800 dark:border-gray-700 dark:text-white"
                    aria-label="Sélectionner la taille du texte"
                  >
                    <option value="small">Petit</option>
                    <option value="medium">Moyen</option>
                    <option value="large">Grand</option>
                  </select>
                  <p className="mt-2 text-sm text-gray-500 dark:text-gray-400">Ajustez la taille du texte pour une meilleure lisibilité sur toutes les pages.</p>
                </div>

                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-medium text-gray-900 dark:text-white">Marquer automatiquement comme lu</h3>
                    <p className="text-sm text-gray-500 dark:text-gray-400">Marquer les articles comme lus lorsqu'ils sont ouverts.</p>
                  </div>
                  <button
                    onClick={() => handlePreferenceChange('auto_mark_read', !userPreferences.auto_mark_read)}
                    className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
                      userPreferences.auto_mark_read ? 'bg-blue-700 dark:bg-blue-600' : 'bg-gray-200 dark:bg-gray-700'
                    }`}
                    aria-label={userPreferences.auto_mark_read ? 'Désactiver le marquage automatique' : 'Activer le marquage automatique'}
                  >
                    <span
                      className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                        userPreferences.auto_mark_read ? 'translate-x-6' : 'translate-x-1'
                      }`}
                    />
                  </button>
                </div>

                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-medium text-gray-900 dark:text-white">Afficher les images</h3>
                    <p className="text-sm text-gray-500 dark:text-gray-400">Afficher les images dans les articles et extraits.</p>
                  </div>
                  <button
                    onClick={() => handlePreferenceChange('show_image', !userPreferences.show_image)}
                    className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
                      userPreferences.show_image ? 'bg-blue-700 dark:bg-blue-600' : 'bg-gray-200 dark:bg-gray-700'
                    }`}
                    aria-label={userPreferences.show_image ? 'Masquer les images' : 'Afficher les images'}
                  >
                    <span
                      className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                        userPreferences.show_image ? 'translate-x-6' : 'translate-x-1'
                      }`}
                    />
                  </button>
                </div>

                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-medium text-gray-900 dark:text-white">Mode compact</h3>
                    <p className="text-sm text-gray-500 dark:text-gray-400">Afficher les listes d'articles en mode compact.</p>
                  </div>
                  <button
                    onClick={() => handlePreferenceChange('compact_view', !userPreferences.compact_view)}
                    className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
                      userPreferences.compact_view ? 'bg-blue-700 dark:bg-blue-600' : 'bg-gray-200 dark:bg-gray-700'
                    }`}
                    aria-label={userPreferences.compact_view ? 'Désactiver le mode compact' : 'Activer le mode compact'}
                  >
                    <span
                      className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                        userPreferences.compact_view ? 'translate-x-6' : 'translate-x-1'
                      }`}
                    />
                  </button>
                </div>
              </div>

              <div className="flex justify-end space-x-4 mt-6">
                <button
                  className="px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors dark:border-gray-700 dark:text-gray-300 dark:hover:bg-gray-800"
                  aria-label="Réinitialiser les préférences d'affichage"
                >
                  Réinitialiser
                </button>
                <button
                  onClick={savePreferences}
                  className="px-6 py-2 bg-blue-700 text-white rounded-lg hover:bg-blue-800 transition-colors dark:bg-blue-600 dark:hover:bg-blue-700"
                  aria-label="Sauvegarder les préférences d'affichage"
                >
                  Sauvegarder
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}