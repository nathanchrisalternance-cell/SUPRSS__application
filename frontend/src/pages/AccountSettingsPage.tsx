// src/pages/ProfileSettings.tsx
import React, { useState, useEffect } from 'react';

// API
import api from '@/api';
import { getUserProfile, updateUserProfile } from '@/api/users';

// UI
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { 
  User, 
  Mail, 
  Lock, 
  Eye, 
  EyeOff, 
  Phone, 
  AtSign, 
  User as UserIcon,
  Settings,
  Palette,
  Monitor,
  Sun,
  Moon,
  Type,
  Globe,
  Clock,
  Bell,
  Shield,
  Info,
  Camera
} from 'lucide-react';

// Types
interface UserPreferences {
  theme?: 'light' | 'dark' | 'auto';
  font_size?: number;
  language?: string;
  timezone?: string;
  email_notifications?: boolean;
  push_notifications?: boolean;
}

interface User {
  id: string;
  username: string;
  email: string;
  first_name?: string;
  last_name?: string;
  bio?: string;
  avatar?: string;
  phone?: string;
  date_of_birth?: string | null;
  is_active: boolean;
  is_verified: boolean;
  last_login: string;
  last_activity: string;
  created_at: string;
  updated_at: string;
  full_name: string;
  preferences?: UserPreferences;
}

export default function ProfileSettings() {
  const [activeTab, setActiveTab] = useState<'profile' | 'security' | 'preferences'>('profile');
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [changingPassword, setChangingPassword] = useState(false);
  const [isDarkMode, setIsDarkMode] = useState(false);

  // Pour le mot de passe
  const [passwordData, setPasswordData] = useState({
    old_password: '',
    new_password: '',
    confirm_password: '',
  });
  const [showPasswordFields, setShowPasswordFields] = useState({
    old: false,
    new: false,
    confirm: false,
  });

  // Initialiser le thème
  useEffect(() => {
    const savedTheme = localStorage.getItem('theme');
    const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    
    if (savedTheme === 'dark' || (!savedTheme && systemPrefersDark)) {
      setIsDarkMode(true);
      document.documentElement.classList.add('dark');
    }
  }, []);

  // Toggle theme
  const toggleTheme = () => {
    const newTheme = !isDarkMode;
    setIsDarkMode(newTheme);
    
    if (newTheme) {
      document.documentElement.classList.add('dark');
      localStorage.setItem('theme', 'dark');
    } else {
      document.documentElement.classList.remove('dark');
      localStorage.setItem('theme', 'light');
    }

    // Mettre à jour les préférences utilisateur
    if (user) {
      setUser(prev => ({
        ...prev!,
        preferences: { 
          ...prev!.preferences, 
          theme: newTheme ? 'dark' : 'light' 
        }
      }));
    }
  };

  // 🔹 Charger le profil
  useEffect(() => {
    const loadProfile = async () => {
      try {
        const profile = await getUserProfile(api)();
        setUser(profile);
        
        // Appliquer le thème des préférences
        if (profile.preferences?.theme) {
          const isDark = profile.preferences.theme === 'dark';
          setIsDarkMode(isDark);
          if (isDark) {
            document.documentElement.classList.add('dark');
          } else {
            document.documentElement.classList.remove('dark');
          }
        }
      } catch (error: any) {
        if (error.response?.status === 401) {
          localStorage.removeItem('authToken');
          localStorage.removeItem('refreshToken');
          window.location.href = '/signIn';
        } else {
          alert("❌ Impossible de charger le profil.");
        }
      } finally {
        setLoading(false);
      }
    };

    const token = localStorage.getItem('authToken');
    if (!token) {
      window.location.href = '/signIn';
    } else {
      loadProfile();
    }
  }, []);

  // 🔹 Mise à jour du profil
  const handleProfileSubmit = async (e) => {
    e.preventDefault();
    if (!user) return;

    setSaving(true);
    try {
      await updateUserProfile(api)(user);
      const freshProfile = await getUserProfile(api)();
      setUser(freshProfile);
      
      // Toast success (remplace alert)
      const toast = document.createElement('div');
      toast.className = 'fixed top-4 right-4 bg-green-500 text-white px-6 py-3 rounded-lg shadow-lg z-50 animate-in slide-in-from-top';
      toast.textContent = '✅ Profil mis à jour avec succès !';
      document.body.appendChild(toast);
      setTimeout(() => toast.remove(), 3000);
    } catch (error: any) {
      console.error("Erreur mise à jour :", error);
      alert("❌ " + (error.response?.data?.detail || "Échec de la mise à jour"));
    } finally {
      setSaving(false);
    }
  };

  // 🔹 Mise à jour du mot de passe
  const handleChangePassword = async (e) => {
    e.preventDefault();

    const payload = {
      current_password: passwordData.old_password,
      new_password: passwordData.new_password,
      new_password_confirm: passwordData.confirm_password,
    };

    if (payload.new_password !== payload.new_password_confirm) {
      alert("❌ Les mots de passe ne correspondent pas.");
      return;
    }

    setChangingPassword(true);
    try {
      await api.post('/users/change_password/', payload);
      alert("✅ Mot de passe changé avec succès !");
      localStorage.removeItem('authToken');
      localStorage.removeItem('refreshToken');
      window.location.href = '/signIn';
    } catch (error: any) {
      const errors = error.response?.data || {};
      Object.keys(errors).forEach(key => {
        if (Array.isArray(errors[key])) {
          errors[key].forEach(msg => {
            alert(`❌ ${key}: ${msg}`);
          });
        }
      });
    } finally {
      setChangingPassword(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600 dark:text-gray-300">Chargement du profil...</p>
        </div>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900 flex items-center justify-center">
        <div className="text-center text-red-600 dark:text-red-400">
          <p>Impossible de charger le profil.</p>
        </div>
      </div>
    );
  }

  const tabs = [
    { id: 'profile', label: 'Profil', icon: UserIcon },
    { id: 'security', label: 'Sécurité', icon: Shield },
    { id: 'preferences', label: 'Préférences', icon: Settings },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900 py-6 transition-colors duration-300">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header avec avatar */}
        <div className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm rounded-2xl shadow-xl border border-gray-200 dark:border-gray-700 p-8 mb-8">
          <div className="flex items-center space-x-6">
            {/* Avatar */}
            <div className="relative">
              <div className="w-24 h-24 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center text-white text-2xl font-bold">
                {user.avatar ? (
                  <img src={user.avatar} alt="Avatar" className="w-24 h-24 rounded-full object-cover" />
                ) : (
                  user.first_name?.charAt(0) || user.username.charAt(0)
                )}
              </div>
              <button className="absolute -bottom-1 -right-1 bg-blue-500 hover:bg-blue-600 text-white rounded-full p-2 shadow-lg transition-colors">
                <Camera className="w-4 h-4" />
              </button>
            </div>
            
            {/* Informations */}
            <div className="flex-1">
              <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                {user.full_name || user.username}
              </h1>
              <p className="text-gray-600 dark:text-gray-300 text-lg mt-1">{user.email}</p>
              {user.bio && (
                <p className="text-gray-500 dark:text-gray-400 mt-2 italic">{user.bio}</p>
              )}
              <div className="flex items-center space-x-4 mt-3">
                {user.is_verified && (
                  <span className="bg-green-100 dark:bg-green-900 text-green-800 dark:text-green-200 px-3 py-1 rounded-full text-sm font-medium">
                    ✓ Vérifié
                  </span>
                )}
                <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                  user.is_active 
                    ? 'bg-green-100 dark:bg-green-900 text-green-800 dark:text-green-200' 
                    : 'bg-red-100 dark:bg-red-900 text-red-800 dark:text-red-200'
                }`}>
                  {user.is_active ? 'Actif' : 'Inactif'}
                </span>
              </div>
            </div>

            {/* Toggle thème */}
            <button
              onClick={toggleTheme}
              className="bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 p-3 rounded-full transition-colors"
              title={isDarkMode ? 'Mode clair' : 'Mode sombre'}
            >
              {isDarkMode ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
            </button>
          </div>
        </div>

        {/* Navigation avec design moderne */}
        <div className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm rounded-2xl shadow-xl border border-gray-200 dark:border-gray-700 p-2 mb-8">
          <nav className="flex space-x-1">
            {tabs.map(({ id, label, icon: Icon }) => (
              <button
                key={id}
                onClick={() => setActiveTab(id as any)}
                className={`flex items-center space-x-2 px-6 py-3 rounded-xl font-medium transition-all duration-200 ${
                  activeTab === id
                    ? 'bg-gradient-to-r from-blue-500 to-purple-500 text-white shadow-lg transform scale-105'
                    : 'text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 hover:text-gray-900 dark:hover:text-white'
                }`}
              >
                <Icon className="w-5 h-5" />
                <span>{label}</span>
              </button>
            ))}
          </nav>
        </div>

        {/* Contenu principal */}
        <div className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm rounded-2xl shadow-xl border border-gray-200 dark:border-gray-700 p-8">
          {/* === ONGLET PROFIL === */}
          {activeTab === 'profile' && (
            <form onSubmit={handleProfileSubmit} className="space-y-8">
              <div className="flex items-center space-x-3 mb-6">
                <div className="bg-gradient-to-r from-blue-500 to-purple-500 rounded-lg p-2">
                  <UserIcon className="w-6 h-6 text-white" />
                </div>
                <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Informations Personnelles</h2>
              </div>

              <div className="grid lg:grid-cols-2 gap-6">
                {/* Prénom */}
                <div className="space-y-2">
                  <Label className="text-sm font-medium text-gray-700 dark:text-gray-300 flex items-center gap-2">
                    <User className="w-4 h-4" />
                    Prénom
                  </Label>
                  <Input
                    value={user.first_name || ''}
                    onChange={(e) => setUser(prev => ({ ...prev!, first_name: e.target.value }))}
                    className="border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 focus:ring-2 focus:ring-blue-500 focus:border-transparent rounded-xl"
                    placeholder="Votre prénom"
                  />
                </div>

                {/* Nom */}
                <div className="space-y-2">
                  <Label className="text-sm font-medium text-gray-700 dark:text-gray-300 flex items-center gap-2">
                    <User className="w-4 h-4" />
                    Nom
                  </Label>
                  <Input
                    value={user.last_name || ''}
                    onChange={(e) => setUser(prev => ({ ...prev!, last_name: e.target.value }))}
                    className="border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 focus:ring-2 focus:ring-blue-500 focus:border-transparent rounded-xl"
                    placeholder="Votre nom"
                  />
                </div>

                {/* Email */}
                <div className="space-y-2">
                  <Label className="text-sm font-medium text-gray-700 dark:text-gray-300 flex items-center gap-2">
                    <Mail className="w-4 h-4" />
                    Email
                  </Label>
                  <Input
                    type="email"
                    value={user.email}
                    disabled
                    className="bg-gray-100 dark:bg-gray-600 border-gray-300 dark:border-gray-600 rounded-xl cursor-not-allowed"
                  />
                </div>

                {/* Téléphone */}
                <div className="space-y-2">
                  <Label className="text-sm font-medium text-gray-700 dark:text-gray-300 flex items-center gap-2">
                    <Phone className="w-4 h-4" />
                    Téléphone
                  </Label>
                  <Input
                    type="tel"
                    value={user.phone || ''}
                    onChange={(e) => setUser(prev => ({ ...prev!, phone: e.target.value }))}
                    className="border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 focus:ring-2 focus:ring-blue-500 focus:border-transparent rounded-xl"
                    placeholder="+33 6 12 34 56 78"
                  />
                </div>

                {/* Username */}
                <div className="space-y-2">
                  <Label className="text-sm font-medium text-gray-700 dark:text-gray-300 flex items-center gap-2">
                    <AtSign className="w-4 h-4" />
                    Nom d'utilisateur
                  </Label>
                  <Input
                    value={user.username}
                    onChange={(e) => setUser(prev => ({ ...prev!, username: e.target.value }))}
                    className="border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 focus:ring-2 focus:ring-blue-500 focus:border-transparent rounded-xl"
                  />
                </div>

                {/* Bio */}
                <div className="lg:col-span-2 space-y-2">
                  <Label className="text-sm font-medium text-gray-700 dark:text-gray-300">Bio</Label>
                  <textarea
                    value={user.bio || ''}
                    onChange={(e) => setUser(prev => ({ ...prev!, bio: e.target.value }))}
                    className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                    rows={4}
                    placeholder="Parlez un peu de vous..."
                  />
                </div>
              </div>

              <div className="flex justify-end pt-6 border-t border-gray-200 dark:border-gray-600">
                <Button 
                  type="submit" 
                  disabled={saving}
                  className="bg-gradient-to-r from-blue-500 to-purple-500 hover:from-blue-600 hover:to-purple-600 text-white px-8 py-3 rounded-xl font-medium shadow-lg transition-all duration-200 transform hover:scale-105"
                >
                  {saving ? (
                    <>
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                      Sauvegarde...
                    </>
                  ) : (
                    'Sauvegarder les modifications'
                  )}
                </Button>
              </div>
            </form>
          )}

          {/* === ONGLET SÉCURITÉ === */}
          {activeTab === 'security' && (
            <div className="space-y-8">
              <div className="flex items-center space-x-3 mb-6">
                <div className="bg-gradient-to-r from-red-500 to-orange-500 rounded-lg p-2">
                  <Shield className="w-6 h-6 text-white" />
                </div>
                <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Sécurité du Compte</h2>
              </div>

              <form onSubmit={handleChangePassword} className="max-w-md space-y-6">
                {/* Mot de passe actuel */}
                <div className="space-y-2">
                  <Label className="text-sm font-medium text-gray-700 dark:text-gray-300">
                    Mot de passe actuel
                  </Label>
                  <div className="relative">
                    <Input
                      type={showPasswordFields.old ? 'text' : 'password'}
                      value={passwordData.old_password}
                      onChange={(e) => setPasswordData({ ...passwordData, old_password: e.target.value })}
                      required
                      className="border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 focus:ring-2 focus:ring-red-500 focus:border-transparent rounded-xl pr-12"
                    />
                    <button
                      type="button"
                      onClick={() => setShowPasswordFields(prev => ({ ...prev, old: !prev.old }))}
                      className="absolute inset-y-0 right-0 pr-3 flex items-center text-gray-400 hover:text-gray-600"
                    >
                      {showPasswordFields.old ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
                    </button>
                  </div>
                </div>

                {/* Nouveau mot de passe */}
                <div className="space-y-2">
                  <Label className="text-sm font-medium text-gray-700 dark:text-gray-300">
                    Nouveau mot de passe
                  </Label>
                  <div className="relative">
                    <Input
                      type={showPasswordFields.new ? 'text' : 'password'}
                      value={passwordData.new_password}
                      onChange={(e) => setPasswordData({ ...passwordData, new_password: e.target.value })}
                      required
                      className="border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 focus:ring-2 focus:ring-red-500 focus:border-transparent rounded-xl pr-12"
                    />
                    <button
                      type="button"
                      onClick={() => setShowPasswordFields(prev => ({ ...prev, new: !prev.new }))}
                      className="absolute inset-y-0 right-0 pr-3 flex items-center text-gray-400 hover:text-gray-600"
                    >
                      {showPasswordFields.new ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
                    </button>
                  </div>
                </div>

                {/* Confirmer mot de passe */}
                <div className="space-y-2">
                  <Label className="text-sm font-medium text-gray-700 dark:text-gray-300">
                    Confirmer le nouveau mot de passe
                  </Label>
                  <div className="relative">
                    <Input
                      type={showPasswordFields.confirm ? 'text' : 'password'}
                      value={passwordData.confirm_password}
                      onChange={(e) => setPasswordData({ ...passwordData, confirm_password: e.target.value })}
                      required
                      className="border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 focus:ring-2 focus:ring-red-500 focus:border-transparent rounded-xl pr-12"
                    />
                    <button
                      type="button"
                      onClick={() => setShowPasswordFields(prev => ({ ...prev, confirm: !prev.confirm }))}
                      className="absolute inset-y-0 right-0 pr-3 flex items-center text-gray-400 hover:text-gray-600"
                    >
                      {showPasswordFields.confirm ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
                    </button>
                  </div>
                </div>

                <Button 
                  type="submit" 
                  disabled={changingPassword}
                  className="w-full bg-gradient-to-r from-red-500 to-orange-500 hover:from-red-600 hover:to-orange-600 text-white py-3 rounded-xl font-medium shadow-lg transition-all duration-200"
                >
                  {changingPassword ? (
                    <>
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                      Changement en cours...
                    </>
                  ) : (
                    'Changer le mot de passe'
                  )}
                </Button>

                <div className="bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-800 rounded-xl p-4 mt-4">
                  <p className="text-sm text-amber-800 dark:text-amber-200">
                    ⚠️ <strong>Important :</strong> Changer votre mot de passe vous déconnectera automatiquement de tous vos appareils.
                  </p>
                </div>
              </form>
            </div>
          )}

          {/* === ONGLET PRÉFÉRENCES === */}
          {activeTab === 'preferences' && (
            <div className="space-y-8">
              <div className="flex items-center space-x-3 mb-6">
                <div className="bg-gradient-to-r from-green-500 to-teal-500 rounded-lg p-2">
                  <Settings className="w-6 h-6 text-white" />
                </div>
                <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Préférences</h2>
              </div>

              <div className="grid lg:grid-cols-2 gap-8">
                {/* Apparence */}
                <div className="space-y-6">
                  <h3 className="text-lg font-semibold text-gray-900 dark:text-white flex items-center gap-2">
                    <Palette className="w-5 h-5" />
                    Apparence
                  </h3>

                  {/* Thème */}
                  <div className="space-y-3">
                    <Label className="text-sm font-medium text-gray-700 dark:text-gray-300">
                      Thème
                    </Label>
                    <div className="grid grid-cols-3 gap-3">
                      {[
                        { value: 'light', label: 'Clair', icon: Sun },
                        { value: 'dark', label: 'Sombre', icon: Moon },
                        { value: 'auto', label: 'Auto', icon: Monitor }
                      ].map(({ value, label, icon: Icon }) => (
                        <button
                          key={value}
                          type="button"
                          onClick={() => {
                            if (value === 'auto') {
                              const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
                              setIsDarkMode(systemPrefersDark);
                              document.documentElement.classList.toggle('dark', systemPrefersDark);
                              localStorage.removeItem('theme');
                            } else {
                              const isDark = value === 'dark';
                              setIsDarkMode(isDark);
                              document.documentElement.classList.toggle('dark', isDark);
                              localStorage.setItem('theme', value);
                            }
                            
                            setUser(prev => ({
                              ...prev!,
                              preferences: { ...prev!.preferences, theme: value as any }
                            }));
                          }}
                          className={`flex flex-col items-center p-4 rounded-xl border-2 transition-all ${
                            user.preferences?.theme === value
                              ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20'
                              : 'border-gray-200 dark:border-gray-600 hover:border-gray-300 dark:hover:border-gray-500'
                          }`}
                        >
                          <Icon className="w-6 h-6 mb-2" />
                          <span className="text-sm font-medium">{label}</span>
                        </button>
                      ))}
                    </div>
                  </div>

                  {/* Taille de police */}
                  <div className="space-y-3">
                    <Label className="text-sm font-medium text-gray-700 dark:text-gray-300 flex items-center gap-2">
                      <Type className="w-4 h-4" />
                      Taille du texte
                    </Label>
                    <div className="space-y-3">
                      <input
                        type="range"
                        min="12"
                        max="20"
                        value={user.preferences?.font_size || 14}
                        onChange={(e) => {
                          const size = parseInt(e.target.value);
                          document.documentElement.style.fontSize = `${size}px`;
                          setUser(prev => ({
                            ...prev!,
                            preferences: { ...prev!.preferences, font_size: size }
                          }));
                        }}
                        className="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-lg appearance-none cursor-pointer slider"
                      />
                      <div className="flex justify-between text-sm text-gray-500 dark:text-gray-400">
                        <span>Petit (12px)</span>
                        <span>Moyen (16px)</span>
                        <span>Grand (20px)</span>
                      </div>
                      <div className="text-center">
                        <span className="text-sm bg-gray-100 dark:bg-gray-700 px-3 py-1 rounded-full">
                          Actuel: {user.preferences?.font_size || 14}px
                        </span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Localisation */}
                <div className="space-y-6">
                  <h3 className="text-lg font-semibold text-gray-900 dark:text-white flex items-center gap-2">
                    <Globe className="w-5 h-5" />
                    Localisation
                  </h3>

                  {/* Langue */}
                  <div className="space-y-2">
                    <Label className="text-sm font-medium text-gray-700 dark:text-gray-300">
                      Langue
                    </Label>
                    <select
                      value={user.preferences?.language || 'fr'}
                      onChange={(e) => setUser(prev => ({
                        ...prev!,
                        preferences: { ...prev!.preferences, language: e.target.value }
                      }))}
                      className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    >
                      <option value="fr">🇫🇷 Français</option>
                      <option value="en">🇺🇸 English</option>
                      <option value="es">🇪🇸 Español</option>
                      <option value="de">🇩🇪 Deutsch</option>
                    </select>
                  </div>

                  {/* Fuseau horaire */}
                  <div className="space-y-2">
                    <Label className="text-sm font-medium text-gray-700 dark:text-gray-300 flex items-center gap-2">
                      <Clock className="w-4 h-4" />
                      Fuseau horaire
                    </Label>
                    <select
                      value={user.preferences?.timezone || 'Europe/Paris'}
                      onChange={(e) => setUser(prev => ({
                        ...prev!,
                        preferences: { ...prev!.preferences, timezone: e.target.value }
                      }))}
                      className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    >
                      <option value="Europe/Paris">🇫🇷 Europe/Paris (GMT+1)</option>
                      <option value="America/New_York">🇺🇸 America/New_York (GMT-5)</option>
                      <option value="America/Los_Angeles">🇺🇸 America/Los_Angeles (GMT-8)</option>
                      <option value="Asia/Tokyo">🇯🇵 Asia/Tokyo (GMT+9)</option>
                      <option value="Europe/London">🇬🇧 Europe/London (GMT+0)</option>
                      <option value="Australia/Sydney">🇦🇺 Australia/Sydney (GMT+10)</option>
                    </select>
                  </div>
                </div>

                {/* Notifications */}
                <div className="lg:col-span-2 space-y-6">
                  <h3 className="text-lg font-semibold text-gray-900 dark:text-white flex items-center gap-2">
                    <Bell className="w-5 h-5" />
                    Notifications
                  </h3>

                  <div className="grid md:grid-cols-2 gap-6">
                    {/* Notifications email */}
                    <div className="bg-gray-50 dark:bg-gray-700/50 rounded-xl p-6 border border-gray-200 dark:border-gray-600">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center space-x-3">
                          <div className="bg-blue-100 dark:bg-blue-900 rounded-lg p-2">
                            <Mail className="w-5 h-5 text-blue-600 dark:text-blue-400" />
                          </div>
                          <div>
                            <h4 className="font-medium text-gray-900 dark:text-white">
                              Notifications Email
                            </h4>
                            <p className="text-sm text-gray-500 dark:text-gray-400">
                              Recevoir des notifications par email
                            </p>
                          </div>
                        </div>
                        <label className="relative inline-flex items-center cursor-pointer">
                          <input
                            type="checkbox"
                            className="sr-only peer"
                            checked={user.preferences?.email_notifications ?? true}
                            onChange={(e) => setUser(prev => ({
                              ...prev!,
                              preferences: { 
                                ...prev!.preferences, 
                                email_notifications: e.target.checked 
                              }
                            }))}
                          />
                          <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 dark:peer-focus:ring-blue-800 rounded-full peer dark:bg-gray-700 peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all dark:border-gray-600 peer-checked:bg-blue-600"></div>
                        </label>
                      </div>
                    </div>

                    {/* Notifications push */}
                    <div className="bg-gray-50 dark:bg-gray-700/50 rounded-xl p-6 border border-gray-200 dark:border-gray-600">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center space-x-3">
                          <div className="bg-green-100 dark:bg-green-900 rounded-lg p-2">
                            <Bell className="w-5 h-5 text-green-600 dark:text-green-400" />
                          </div>
                          <div>
                            <h4 className="font-medium text-gray-900 dark:text-white">
                              Notifications Push
                            </h4>
                            <p className="text-sm text-gray-500 dark:text-gray-400">
                              Recevoir des notifications instantanées
                            </p>
                          </div>
                        </div>
                        <label className="relative inline-flex items-center cursor-pointer">
                          <input
                            type="checkbox"
                            className="sr-only peer"
                            checked={user.preferences?.push_notifications ?? false}
                            onChange={(e) => setUser(prev => ({
                              ...prev!,
                              preferences: { 
                                ...prev!.preferences, 
                                push_notifications: e.target.checked 
                              }
                            }))}
                          />
                          <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-green-300 dark:peer-focus:ring-green-800 rounded-full peer dark:bg-gray-700 peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all dark:border-gray-600 peer-checked:bg-green-600"></div>
                        </label>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Bouton de sauvegarde pour les préférences */}
              <div className="flex justify-end pt-6 border-t border-gray-200 dark:border-gray-600">
                <Button 
                  onClick={handleProfileSubmit}
                  disabled={saving}
                  className="bg-gradient-to-r from-green-500 to-teal-500 hover:from-green-600 hover:to-teal-600 text-white px-8 py-3 rounded-xl font-medium shadow-lg transition-all duration-200 transform hover:scale-105"
                >
                  {saving ? (
                    <>
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                      Sauvegarde...
                    </>
                  ) : (
                    'Sauvegarder les préférences'
                  )}
                </Button>
              </div>
            </div>
          )}
        </div>

        {/* Informations du compte - Section séparée */}
        <div className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm rounded-2xl shadow-xl border border-gray-200 dark:border-gray-700 p-8 mt-8">
          <div className="flex items-center space-x-3 mb-6">
            <div className="bg-gradient-to-r from-gray-500 to-gray-600 rounded-lg p-2">
              <Info className="w-6 h-6 text-white" />
            </div>
            <h3 className="text-2xl font-bold text-gray-900 dark:text-white">Informations du Compte</h3>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            <div className="bg-gradient-to-br from-blue-50 to-blue-100 dark:from-blue-900/20 dark:to-blue-800/20 rounded-xl p-4 border border-blue-200 dark:border-blue-800">
              <div className="text-sm text-blue-600 dark:text-blue-400 font-medium mb-1">ID Utilisateur</div>
              <div className="text-lg font-bold text-blue-900 dark:text-blue-100 font-mono">{user.id.slice(0, 8)}...</div>
            </div>

            <div className="bg-gradient-to-br from-green-50 to-green-100 dark:from-green-900/20 dark:to-green-800/20 rounded-xl p-4 border border-green-200 dark:border-green-800">
              <div className="text-sm text-green-600 dark:text-green-400 font-medium mb-1">Membre depuis</div>
              <div className="text-lg font-bold text-green-900 dark:text-green-100">
                {new Date(user.created_at).toLocaleDateString('fr-FR', {
                  day: 'numeric',
                  month: 'short',
                  year: 'numeric'
                })}
              </div>
            </div>

            <div className="bg-gradient-to-br from-purple-50 to-purple-100 dark:from-purple-900/20 dark:to-purple-800/20 rounded-xl p-4 border border-purple-200 dark:border-purple-800">
              <div className="text-sm text-purple-600 dark:text-purple-400 font-medium mb-1">Dernière connexion</div>
              <div className="text-lg font-bold text-purple-900 dark:text-purple-100">
                {new Date(user.last_login).toLocaleDateString('fr-FR', {
                  day: 'numeric',
                  month: 'short'
                })}
              </div>
            </div>

            <div className="bg-gradient-to-br from-orange-50 to-orange-100 dark:from-orange-900/20 dark:to-orange-800/20 rounded-xl p-4 border border-orange-200 dark:border-orange-800">
              <div className="text-sm text-orange-600 dark:text-orange-400 font-medium mb-1">Statut</div>
              <div className="flex items-center space-x-2">
                <div className={`w-3 h-3 rounded-full ${user.is_active ? 'bg-green-500' : 'bg-red-500'} animate-pulse`}></div>
                <span className="text-lg font-bold text-orange-900 dark:text-orange-100">
                  {user.is_active ? 'Actif' : 'Inactif'}
                </span>
              </div>
            </div>
          </div>

          <div className="mt-6 pt-6 border-t border-gray-200 dark:border-gray-600">
            <div className="text-center text-sm text-gray-500 dark:text-gray-400">
              <p>Dernière mise à jour du profil : {new Date(user.updated_at).toLocaleString('fr-FR')}</p>
            </div>
          </div>
        </div>
      </div>

    <style>{`
  .slider::-webkit-slider-thumb {
    appearance: none;
    height: 20px;
    width: 20px;
    border-radius: 50%;
    background: linear-gradient(45deg, #3b82f6, #8b5cf6);
    cursor: pointer;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
  }

  .slider::-moz-range-thumb {
    height: 20px;
    width: 20px;
    border-radius: 50%;
    background: linear-gradient(45deg, #3b82f6, #8b5cf6);
    cursor: pointer;
    border: none;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
  }

  @keyframes animate-in {
    from {
      opacity: 0;
      transform: translateY(-10px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  .animate-in {
    animation: animate-in 0.3s ease-out;
  }
`}</style>

    </div>
  );
}