import React, { useState, useEffect } from 'react';
import { 
  Search, 
  Filter, 
  Star, 
  StarOff, 
  Eye, 
  EyeOff, 
  MessageCircle, 
  Calendar, 
  User, 
  ExternalLink,
  Sun,
  Moon,
  ChevronDown,
  Send,
  Heart,
  Reply
} from 'lucide-react';

const ArticleManagement = () => {
  const [darkMode, setDarkMode] = useState(false);
  const [currentView, setCurrentView] = useState('list'); // 'list' or 'detail'
  const [selectedArticle, setSelectedArticle] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterSource, setFilterSource] = useState('all');
  const [filterStatus, setFilterStatus] = useState('all');
  const [filterFavorites, setFilterFavorites] = useState(false);
  const [filterCategory, setFilterCategory] = useState('all');
  const [newComment, setNewComment] = useState('');

  // Données fictives d'exemple
  const [articles, setArticles] = useState([
    {
      id: 1,
      title: "L'intelligence artificielle transforme l'industrie tech",
      author: "Marie Dubois",
      date: "2025-08-27T10:30:00Z",
      source: "Le Monde",
      category: "Technologie",
      summary: "Les avancées en IA révolutionnent les méthodes de travail dans le secteur technologique...",
      content: "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat.",
      link: "https://example.com/article-1",
      isRead: false,
      isFavorite: true,
      comments: [
        {
          id: 1,
          author: "Pierre Martin",
          content: "Article très intéressant ! Les exemples concrets aident à comprendre.",
          date: "2025-08-27T11:00:00Z",
          likes: 3
        },
        {
          id: 2,
          author: "Sophie Laurent",
          content: "Je ne suis pas entièrement d'accord avec cette vision...",
          date: "2025-08-27T12:15:00Z",
          likes: 1
        }
      ]
    },
    {
      id: 2,
      title: "Nouveautés React 19 : ce qui change pour les développeurs",
      author: "Alex Chen",
      date: "2025-08-26T15:45:00Z",
      source: "Hacker News",
      category: "Développement",
      summary: "React 19 apporte de nombreuses améliorations pour l'expérience développeur...",
      content: "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.",
      link: "https://example.com/article-2",
      isRead: true,
      isFavorite: false,
      comments: []
    },
    {
      id: 3,
      title: "Le futur des énergies renouvelables en Europe",
      author: "Dr. Emma Wilson",
      date: "2025-08-25T09:20:00Z",
      source: "Science Daily",
      category: "Environnement",
      summary: "Une analyse approfondie des tendances énergétiques européennes...",
      content: "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.",
      link: "https://example.com/article-3",
      isRead: false,
      isFavorite: true,
      comments: [
        {
          id: 3,
          author: "Marc Dubois",
          content: "Excellente analyse ! Les graphiques sont très parlants.",
          date: "2025-08-25T10:30:00Z",
          likes: 5
        }
      ]
    }
  ]);

  const sources = [...new Set(articles.map(a => a.source))];
  const categories = [...new Set(articles.map(a => a.category))];

  const filteredArticles = articles.filter(article => {
    const matchesSearch = article.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         article.content.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         article.author.toLowerCase().includes(searchTerm.toLowerCase());
    
    const matchesSource = filterSource === 'all' || article.source === filterSource;
    const matchesStatus = filterStatus === 'all' || 
                         (filterStatus === 'read' && article.isRead) ||
                         (filterStatus === 'unread' && !article.isRead);
    const matchesFavorites = !filterFavorites || article.isFavorite;
    const matchesCategory = filterCategory === 'all' || article.category === filterCategory;

    return matchesSearch && matchesSource && matchesStatus && matchesFavorites && matchesCategory;
  });

  const toggleReadStatus = (articleId) => {
    setArticles(prev => prev.map(article =>
      article.id === articleId ? { ...article, isRead: !article.isRead } : article
    ));
  };

  const toggleFavorite = (articleId) => {
    setArticles(prev => prev.map(article =>
      article.id === articleId ? { ...article, isFavorite: !article.isFavorite } : article
    ));
  };

  const addComment = () => {
    if (!newComment.trim() || !selectedArticle) return;

    const comment = {
      id: Date.now(),
      author: "Utilisateur Actuel",
      content: newComment,
      date: new Date().toISOString(),
      likes: 0
    };

    setArticles(prev => prev.map(article =>
      article.id === selectedArticle.id 
        ? { ...article, comments: [...article.comments, comment] }
        : article
    ));

    setSelectedArticle(prev => ({
      ...prev,
      comments: [...prev.comments, comment]
    }));

    setNewComment('');
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('fr-FR', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const ArticleList = () => (
    <div className={`min-h-screen transition-colors duration-200 ${darkMode ? 'bg-gray-900 text-white' : 'bg-gray-50 text-gray-900'}`}>
      {/* Header */}
      <div className={`sticky top-0 z-10 ${darkMode ? 'bg-gray-800 border-gray-700' : 'bg-white border-gray-200'} border-b px-3 sm:px-6 py-4`}>
        <div className="flex items-center justify-between mb-4">
          <h1 className="text-xl sm:text-2xl font-bold"> Articles Disponible</h1>
          <button
            onClick={() => setDarkMode(!darkMode)}
            className={`p-2 rounded-lg transition-colors ${darkMode ? 'bg-gray-700 hover:bg-gray-600' : 'bg-gray-200 hover:bg-gray-300'}`}
          >
            {darkMode ? <Sun size={20} /> : <Moon size={20} />}
          </button>
        </div>

        {/* Barre de recherche */}
        <div className="relative mb-4">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
          <input
            type="text"
            placeholder="Rechercher dans les articles..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className={`w-full pl-10 pr-4 py-3 rounded-lg border transition-colors text-sm sm:text-base ${
              darkMode 
                ? 'bg-gray-700 border-gray-600 text-white placeholder-gray-400' 
                : 'bg-white border-gray-300 text-gray-900 placeholder-gray-500'
            } focus:outline-none focus:ring-2 focus:ring-blue-500`}
          />
        </div>

        {/* Filtres */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-5 gap-2 sm:gap-4">
          <select
            value={filterSource}
            onChange={(e) => setFilterSource(e.target.value)}
            className={`px-3 py-2 rounded-lg border transition-colors text-sm ${
              darkMode ? 'bg-gray-700 border-gray-600 text-white' : 'bg-white border-gray-300'
            } focus:outline-none focus:ring-2 focus:ring-blue-500`}
          >
            <option value="all">Toutes les sources</option>
            {sources.map(source => (
              <option key={source} value={source}>{source}</option>
            ))}
          </select>

          <select
            value={filterCategory}
            onChange={(e) => setFilterCategory(e.target.value)}
            className={`px-3 py-2 rounded-lg border transition-colors text-sm ${
              darkMode ? 'bg-gray-700 border-gray-600 text-white' : 'bg-white border-gray-300'
            } focus:outline-none focus:ring-2 focus:ring-blue-500`}
          >
            <option value="all">Toutes les catégories</option>
            {categories.map(category => (
              <option key={category} value={category}>{category}</option>
            ))}
          </select>

          <select
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
            className={`px-3 py-2 rounded-lg border transition-colors text-sm ${
              darkMode ? 'bg-gray-700 border-gray-600 text-white' : 'bg-white border-gray-300'
            } focus:outline-none focus:ring-2 focus:ring-blue-500`}
          >
            <option value="all">Tous les statuts</option>
            <option value="read">Lu</option>
            <option value="unread">Non lu</option>
          </select>

          <button
            onClick={() => setFilterFavorites(!filterFavorites)}
            className={`flex items-center justify-center gap-2 px-3 py-2 rounded-lg transition-colors text-sm col-span-1 sm:col-span-2 lg:col-span-1 ${
              filterFavorites
                ? 'bg-yellow-500 text-white'
                : darkMode ? 'bg-gray-700 border border-gray-600 text-white hover:bg-gray-600' : 'bg-white border border-gray-300 hover:bg-gray-50'
            }`}
          >
            <Star size={16} fill={filterFavorites ? 'white' : 'none'} />
            <span className="hidden sm:inline">Favoris uniquement</span>
            <span className="sm:hidden">Favoris</span>
          </button>
        </div>
      </div>

      {/* Liste des articles */}
      <div className="px-3 sm:px-6 py-4">
        <div className="mb-4 text-sm text-gray-500">
          {filteredArticles.length} article(s) trouvé(s)
        </div>
        
        <div className="space-y-4">
          {filteredArticles.map(article => (
            <div
              key={article.id}
              className={`rounded-lg border transition-all duration-200 hover:shadow-lg cursor-pointer ${
                darkMode 
                  ? 'bg-gray-800 border-gray-700 hover:bg-gray-750' 
                  : 'bg-white border-gray-200 hover:bg-gray-50'
              } ${!article.isRead ? 'border-l-4 border-l-blue-500' : ''}`}
              onClick={() => {
                setSelectedArticle(article);
                setCurrentView('detail');
              }}
            >
              <div className="p-4 sm:p-6">
                <div className="mb-3">
                  <h3 className={`text-lg font-semibold mb-3 line-clamp-2 ${!article.isRead ? 'text-blue-600' : ''}`}>
                    {article.title}
                  </h3>
                  <div className="flex flex-wrap items-center gap-2 sm:gap-4 text-xs sm:text-sm text-gray-500 mb-3">
                    <span className="flex items-center gap-1">
                      <User size={12} sm:size={14} />
                      <span className="truncate max-w-24 sm:max-w-none">{article.author}</span>
                    </span>
                    <span className="flex items-center gap-1">
                      <Calendar size={12} sm:size={14} />
                      <span className="hidden sm:inline">{formatDate(article.date)}</span>
                      <span className="sm:hidden">{new Date(article.date).toLocaleDateString('fr-FR')}</span>
                    </span>
                    <span className={`px-2 py-1 rounded-full text-xs ${
                      darkMode ? 'bg-gray-700 text-gray-300' : 'bg-gray-100 text-gray-600'
                    }`}>
                      {article.source}
                    </span>
                    <span className={`px-2 py-1 rounded-full text-xs ${
                      darkMode ? 'bg-blue-900 text-blue-300' : 'bg-blue-100 text-blue-600'
                    }`}>
                      {article.category}
                    </span>
                  </div>
                  <p className="text-gray-600 dark:text-gray-300 mb-4 text-sm sm:text-base line-clamp-3">
                    {article.summary}
                  </p>
                </div>

                <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
                  <div className="flex flex-wrap items-center gap-2">
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        toggleReadStatus(article.id);
                      }}
                      className={`flex items-center gap-1 px-2 sm:px-3 py-1.5 rounded-lg text-xs sm:text-sm transition-colors ${
                        article.isRead
                          ? darkMode ? 'bg-gray-700 hover:bg-gray-600' : 'bg-gray-100 hover:bg-gray-200'
                          : 'bg-blue-500 text-white hover:bg-blue-600'
                      }`}
                    >
                      {article.isRead ? <EyeOff size={14} /> : <Eye size={14} />}
                      <span className="hidden sm:inline">
                        {article.isRead ? 'Marquer non lu' : 'Marquer lu'}
                      </span>
                    </button>

                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        toggleFavorite(article.id);
                      }}
                      className={`flex items-center gap-1 px-2 sm:px-3 py-1.5 rounded-lg text-xs sm:text-sm transition-colors ${
                        article.isFavorite
                          ? 'bg-yellow-500 text-white hover:bg-yellow-600'
                          : darkMode ? 'bg-gray-700 hover:bg-gray-600' : 'bg-gray-100 hover:bg-gray-200'
                      }`}
                    >
                      <Star size={14} fill={article.isFavorite ? 'white' : 'none'} />
                      <span className="hidden sm:inline">
                        {article.isFavorite ? 'Retirer' : 'Favoris'}
                      </span>
                    </button>

                    <a
                      href={article.link}
                      target="_blank"
                      rel="noopener noreferrer"
                      onClick={(e) => e.stopPropagation()}
                      className={`flex items-center gap-1 px-2 sm:px-3 py-1.5 rounded-lg text-xs sm:text-sm transition-colors ${
                        darkMode ? 'bg-gray-700 hover:bg-gray-600' : 'bg-gray-100 hover:bg-gray-200'
                      }`}
                    >
                      <ExternalLink size={14} />
                      <span className="hidden sm:inline">Lien original</span>
                    </a>
                  </div>

                  <div className="flex items-center gap-2 text-xs sm:text-sm text-gray-500">
                    <MessageCircle size={14} />
                    <span>{article.comments.length} commentaire(s)</span>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>

        {filteredArticles.length === 0 && (
          <div className="text-center py-16">
            <div className={`mx-auto w-16 h-16 rounded-full flex items-center justify-center mb-4 ${
              darkMode ? 'bg-gray-800' : 'bg-gray-200'
            }`}>
              <Search size={24} className="text-gray-400" />
            </div>
            <h3 className="text-lg font-medium mb-2">Aucun article trouvé</h3>
            <p className="text-gray-500 max-w-md mx-auto">
              Essayez de modifier vos filtres ou votre terme de recherche pour trouver des articles.
            </p>
          </div>
        )}
      </div>
    </div>
  );

  const ArticleDetail = () => (
    <div className={`min-h-screen transition-colors duration-200 ${darkMode ? 'bg-gray-900 text-white' : 'bg-gray-50 text-gray-900'}`}>
      {/* Header */}
      <div className={`sticky top-0 z-10 ${darkMode ? 'bg-gray-800 border-gray-700' : 'bg-white border-gray-200'} border-b px-3 sm:px-6 py-4`}>
        <div className="flex items-center justify-between">
          <button
            onClick={() => setCurrentView('list')}
            className={`flex items-center gap-2 px-3 sm:px-4 py-2 rounded-lg transition-colors text-sm sm:text-base ${
              darkMode ? 'bg-gray-700 hover:bg-gray-600' : 'bg-gray-200 hover:bg-gray-300'
            }`}
          >
            ← <span className="hidden sm:inline">Retour à la liste</span><span className="sm:hidden">Retour</span>
          </button>
          <button
            onClick={() => setDarkMode(!darkMode)}
            className={`p-2 rounded-lg transition-colors ${darkMode ? 'bg-gray-700 hover:bg-gray-600' : 'bg-gray-200 hover:bg-gray-300'}`}
          >
            {darkMode ? <Sun size={20} /> : <Moon size={20} />}
          </button>
        </div>
      </div>

      {selectedArticle && (
        <div className="max-w-6xl mx-auto px-3 sm:px-6 py-4 sm:py-8">
          {/* Article Header */}
          <div className={`rounded-lg border p-4 sm:p-6 lg:p-8 mb-6 sm:mb-8 ${darkMode ? 'bg-gray-800 border-gray-700' : 'bg-white border-gray-200'}`}>
            <h1 className="text-xl sm:text-2xl lg:text-3xl font-bold mb-4 leading-tight">{selectedArticle.title}</h1>
            
            <div className="flex flex-wrap items-center gap-2 sm:gap-4 text-xs sm:text-sm text-gray-500 mb-6">
              <span className="flex items-center gap-1">
                <User size={14} sm:size={16} />
                <span className="truncate max-w-32 sm:max-w-none">{selectedArticle.author}</span>
              </span>
              <span className="flex items-center gap-1">
                <Calendar size={14} sm:size={16} />
                <span className="hidden sm:inline">{formatDate(selectedArticle.date)}</span>
                <span className="sm:hidden">{new Date(selectedArticle.date).toLocaleDateString('fr-FR')}</span>
              </span>
              <span className={`px-2 sm:px-3 py-1 rounded-full text-xs ${
                darkMode ? 'bg-gray-700 text-gray-300' : 'bg-gray-100 text-gray-600'
              }`}>
                {selectedArticle.source}
              </span>
              <span className={`px-2 sm:px-3 py-1 rounded-full text-xs ${
                darkMode ? 'bg-blue-900 text-blue-300' : 'bg-blue-100 text-blue-600'
              }`}>
                {selectedArticle.category}
              </span>
            </div>

            <div className="flex flex-wrap items-center gap-2 sm:gap-3 mb-6">
              <button
                onClick={() => toggleReadStatus(selectedArticle.id)}
                className={`flex items-center gap-2 px-3 sm:px-4 py-2 rounded-lg transition-colors text-sm ${
                  selectedArticle.isRead
                    ? darkMode ? 'bg-gray-700 hover:bg-gray-600' : 'bg-gray-100 hover:bg-gray-200'
                    : 'bg-blue-500 text-white hover:bg-blue-600'
                }`}
              >
                {selectedArticle.isRead ? <EyeOff size={16} /> : <Eye size={16} />}
                <span className="hidden sm:inline">
                  {selectedArticle.isRead ? 'Marquer non lu' : 'Marquer lu'}
                </span>
              </button>

              <button
                onClick={() => toggleFavorite(selectedArticle.id)}
                className={`flex items-center gap-2 px-3 sm:px-4 py-2 rounded-lg transition-colors text-sm ${
                  selectedArticle.isFavorite
                    ? 'bg-yellow-500 text-white hover:bg-yellow-600'
                    : darkMode ? 'bg-gray-700 hover:bg-gray-600' : 'bg-gray-100 hover:bg-gray-200'
                }`}
              >
                <Star size={16} fill={selectedArticle.isFavorite ? 'white' : 'none'} />
                <span className="hidden sm:inline">
                  {selectedArticle.isFavorite ? 'Retirer des favoris' : 'Ajouter aux favoris'}
                </span>
              </button>

              <a
                href={selectedArticle.link}
                target="_blank"
                rel="noopener noreferrer"
                className={`flex items-center gap-2 px-3 sm:px-4 py-2 rounded-lg transition-colors text-sm ${
                  darkMode ? 'bg-gray-700 hover:bg-gray-600' : 'bg-gray-100 hover:bg-gray-200'
                }`}
              >
                <ExternalLink size={16} />
                <span className="hidden sm:inline">Voir l'article original</span>
                <span className="sm:hidden">Original</span>
              </a>
            </div>

            <div className="prose max-w-none">
              <p className="text-base sm:text-lg leading-relaxed text-gray-700 dark:text-gray-300">
                {selectedArticle.content}
              </p>
            </div>
          </div>

          {/* Section Commentaires */}
          <div className={`rounded-lg border overflow-hidden ${darkMode ? 'bg-gray-800 border-gray-700' : 'bg-white border-gray-200'}`}>
            {/* Header des commentaires avec gradient */}
            <div className={`p-4 sm:p-6 border-b ${darkMode ? 'border-gray-700 bg-gradient-to-r from-gray-800 to-gray-750' : 'border-gray-200 bg-gradient-to-r from-blue-50 to-indigo-50'}`}>
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-lg sm:text-xl font-semibold flex items-center gap-3">
                  <div className={`p-2 rounded-full ${darkMode ? 'bg-blue-900' : 'bg-blue-500'}`}>
                    <MessageCircle size={20} className="text-white" />
                  </div>
                  <span>Commentaires</span>
                  <span className={`px-3 py-1 rounded-full text-sm ${
                    darkMode ? 'bg-gray-700 text-blue-300' : 'bg-blue-100 text-blue-600'
                  }`}>
                    {selectedArticle.comments.length}
                  </span>
                </h2>
              </div>

              {/* Formulaire d'ajout de commentaire amélioré */}
              <div className={`rounded-xl border-2 border-dashed p-4 transition-all duration-300 ${
                newComment.trim() 
                  ? darkMode ? 'border-blue-500 bg-gray-750' : 'border-blue-400 bg-blue-25'
                  : darkMode ? 'border-gray-600 bg-gray-700' : 'border-gray-300 bg-white'
              }`}>
                <div className="flex flex-col sm:flex-row gap-3">
                  <div className="flex-1">
                    <textarea
                      value={newComment}
                      onChange={(e) => setNewComment(e.target.value)}
                      placeholder="Partagez votre avis sur cet article..."
                      className={`w-full p-4 rounded-xl border-0 resize-none transition-all duration-200 text-sm sm:text-base focus:ring-2 focus:ring-blue-500 ${
                        darkMode 
                          ? 'bg-gray-600 text-white placeholder-gray-400' 
                          : 'bg-gray-50 text-gray-900 placeholder-gray-500'
                      }`}
                      rows={3}
                    />
                    <div className="flex justify-between items-center mt-2 px-2">
                      <span className={`text-xs ${
                        newComment.length > 500 ? 'text-red-500' : 'text-gray-400'
                      }`}>
                        {newComment.length}/500
                      </span>
                  
                    </div>
                  </div>
                  <div className="flex flex-col justify-between">
                    <button
                      onClick={addComment}
                      disabled={!newComment.trim()}
                      className={`px-6 py-3 rounded-xl transition-all duration-200 flex items-center gap-2 font-medium shadow-lg hover:shadow-xl transform hover:-translate-y-0.5 ${
                        newComment.trim()
                          ? 'bg-gradient-to-r from-blue-500 to-indigo-600 text-white hover:from-blue-600 hover:to-indigo-700'
                          : 'bg-gray-300 text-gray-500 cursor-not-allowed shadow-none transform-none'
                      }`}
                    >
                      <Send size={16} />
                      <span className="hidden sm:inline">Publier</span>
                    </button>
                    {newComment.trim() && (
                      <button
                        onClick={() => setNewComment('')}
                        className={`mt-2 px-4 py-2 text-xs rounded-lg transition-colors ${
                          darkMode ? 'text-gray-400 hover:text-white hover:bg-gray-600' : 'text-gray-500 hover:text-gray-700 hover:bg-gray-100'
                        }`}
                      >
                        Annuler
                      </button>
                    )}
                  </div>
                </div>
              </div>
            </div>

            {/* Liste des commentaires */}
            <div className="p-4 sm:p-6">
              {selectedArticle.comments.length === 0 ? (
                <div className="text-center py-12">
                  <div className={`mx-auto w-20 h-20 rounded-full flex items-center justify-center mb-4 ${
                    darkMode ? 'bg-gray-700' : 'bg-gray-100'
                  }`}>
                    <MessageCircle size={32} className="text-gray-400" />
                  </div>
                  <h3 className="text-lg font-medium mb-2">Aucun commentaire pour le moment</h3>
                  <p className="text-gray-500 max-w-md mx-auto">
                    Soyez le premier à partager votre avis sur cet article ! Vos commentaires enrichissent la discussion.
                  </p>
                </div>
              ) : (
                <div className="space-y-6">
                  {selectedArticle.comments.map((comment, index) => (
                    <div key={comment.id} className={`group relative transition-all duration-200 hover:transform hover:scale-[1.02] ${
                      darkMode ? 'hover:bg-gray-750' : 'hover:bg-gray-25'
                    } rounded-xl p-4 sm:p-5`}>
                      {/* Avatar et header du commentaire */}
                      <div className="flex items-start gap-3 sm:gap-4">
                        <div className={`w-10 h-10 sm:w-12 sm:h-12 rounded-full flex items-center justify-center font-bold text-white ${
                          ['bg-blue-500', 'bg-green-500', 'bg-purple-500', 'bg-pink-500', 'bg-indigo-500'][index % 5]
                        }`}>
                          {comment.author.charAt(0).toUpperCase()}
                        </div>
                        
                        <div className="flex-1 min-w-0">
                          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between mb-3">
                            <h4 className="font-semibold text-sm sm:text-base">{comment.author}</h4>
                            <div className="flex items-center gap-2 text-xs sm:text-sm text-gray-500">
                              <Calendar size={12} />
                              <span className="hidden sm:inline">{formatDate(comment.date)}</span>
                              <span className="sm:hidden">{new Date(comment.date).toLocaleDateString('fr-FR')}</span>
                            </div>
                          </div>
                          
                          {/* Contenu du commentaire */}
                          <div className={`rounded-lg p-4 mb-3 ${
                            darkMode ? 'bg-gray-700 border border-gray-600' : 'bg-gray-50 border border-gray-200'
                          }`}>
                            <p className="text-sm sm:text-base leading-relaxed">{comment.content}</p>
                          </div>
                          
                          {/* Actions du commentaire */}
                          <div className="flex items-center gap-4 sm:gap-6">
                            <button className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs sm:text-sm transition-all duration-200 hover:scale-105 ${
                              darkMode ? 'text-gray-400 hover:text-red-400 hover:bg-red-900/20' : 'text-gray-500 hover:text-red-500 hover:bg-red-50'
                            }`}>
                              <Heart size={14} className="hover:fill-current" />
                              <span>{comment.likes}</span>
                              <span className="hidden sm:inline">J'aime</span>
                            </button>
                            
                           
                            
                           
                          </div>
                        </div>
                      </div>
                      
                      {/* Ligne de séparation */}
                      {index < selectedArticle.comments.length - 1 && (
                        <div className={`mt-6 border-b ${darkMode ? 'border-gray-700' : 'border-gray-200'}`}></div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );

  return currentView === 'list' ? <ArticleList /> : <ArticleDetail />;
};

export default ArticleManagement;