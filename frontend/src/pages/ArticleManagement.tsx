import React, { useState, useEffect } from 'react';
import api from '@/api';
import {
  getArticles,
  createArticle,
  addArticleComment,
  getArticleById,
} from '@/api/articles';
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
  Send,
  Heart,
  Plus,
  X,
} from 'lucide-react';

// 🔹 Type Article (doit correspondre à ton backend)
interface Article {
  id: string;
  title: string;
  description: string;
  content: string;
  link: string; // ⚠️ Important : c'est `url`, pas `link`
  image_url?: string;
  author?: string;
  published_date: string;
  feed: {
    id: string;
    title: string;
  };
  categories: Array<{ id: string; name: string }>;
  is_read: boolean;
  is_favorite: boolean;
  comment_count: number;
  status: 'draft' | 'published' | 'archived';
  language: string;
}

const ArticleManagement = () => {
  const [darkMode, setDarkMode] = useState(false);
  const [currentView, setCurrentView] = useState<'list' | 'detail'>('list');
  const [articles, setArticles] = useState<Article[]>([]);
  const [selectedArticle, setSelectedArticle] = useState<Article | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterSource, setFilterSource] = useState('all');
  const [filterStatus, setFilterStatus] = useState('all');
  const [filterFavorites, setFilterFavorites] = useState(false);
  const [filterCategory, setFilterCategory] = useState('all');
  const [newComment, setNewComment] = useState('');

  // Modal de création
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [createForm, setCreateForm] = useState({
    title: '',
    link: '',
    description: '',
    content: '',
    content_type: 'html' as const,
    image_url: '',
    audio_url: '',
    video_url: '',
    author: '',
    author_email: '',
    author_url: '',
    published_date: new Date().toISOString().slice(0, 16), // format yyyy-mm-ddThh:mm
    updated_date: '',
    feed: '',
    categories: [] as string[],
    status: 'published' as const,
    language: 'fr' as const,
    tags: { tags: [] as string[] },
  });

  const [feeds, setFeeds] = useState<{ id: string; title: string }[]>([]);
  const [categoriesList, setCategoriesList] = useState<{ id: string; name: string }[]>([]);

  // Bloque scroll fond
  useEffect(() => {
    if (showCreateModal) {
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = '';
    }
    return () => {
      document.body.style.overflow = '';
    };
  }, [showCreateModal]);

  // Charger données
  const fetchArticles = async () => {
    setLoading(true);
    try {
      const articlesData = await getArticles(api)();
      setArticles(articlesData.results || []);
    } catch (error) {
      console.error('❌ Erreur chargement articles :', error);
      alert('Erreur de chargement des articles.');
    } finally {
      setLoading(false);
    }
  };

  const fetchFeedsAndCategories = async () => {
    try {
      const feedsRes = await api.get('/feeds/');
      setFeeds(feedsRes.data?.results || []);

      const catsRes = await api.get('/categories/');
      const catsData = catsRes.data?.results || catsRes.data || [];
      setCategoriesList(Array.isArray(catsData) ? catsData : []);
    } catch (error) {
      console.error('❌ Erreur chargement flux/cat :', error);
    }
  };

  useEffect(() => {
    fetchArticles();
    fetchFeedsAndCategories();
  }, []);

  // Filtrer
  const filteredArticles = articles.filter((article) => {
    const matchesSearch =
      article.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
      article.author?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      article.description.toLowerCase().includes(searchTerm.toLowerCase());

    const matchesSource = filterSource === 'all' || article.feed?.title === filterSource;
    const matchesStatus = filterStatus === 'all' || article.status === filterStatus;
    const matchesFavorites = !filterFavorites || article.is_favorite;
    const matchesCategory =
      filterCategory === 'all' ||
      article.categories.some((cat) => cat.name === filterCategory);

    return matchesSearch && matchesSource && matchesStatus && matchesFavorites && matchesCategory;
  });

  // Ouvrir détail
  const openArticleDetail = async (articleId: string) => {
    try {
      const article = await getArticleById(api)(articleId);
      setSelectedArticle(article);
      setCurrentView('detail');
    } catch (error) {
      console.error('Erreur chargement article :', error);
      alert('Impossible de charger l’article.');
    }
  };

  // Marquer comme lu
  const toggleRead = async (articleId: string) => {
    try {
      await api.post(`/articles/${articleId}/mark_as_read/`);
      setArticles((prev) =>
        prev.map((a) => (a.id === articleId ? { ...a, is_read: !a.is_read } : a))
      );
      if (selectedArticle?.id === articleId) {
        setSelectedArticle({ ...selectedArticle, is_read: !selectedArticle.is_read });
      }
    } catch (error) {
      console.error('Erreur toggle read :', error);
    }
  };

  // Marquer comme favori
  const toggleFavorite = async (articleId: string) => {
    try {
      await api.post(`/articles/${articleId}/toggle_favorite/`);
      setArticles((prev) =>
        prev.map((a) => (a.id === articleId ? { ...a, is_favorite: !a.is_favorite } : a))
      );
      if (selectedArticle?.id === articleId) {
        setSelectedArticle({ ...selectedArticle, is_favorite: !selectedArticle.is_favorite });
      }
    } catch (error) {
      console.error('Erreur toggle favorite :', error);
    }
  };

  // Ajouter commentaire
  const handleAddComment = async () => {
    if (!newComment.trim() || !selectedArticle) return;

    try {
      const comment = await addArticleComment(api)(selectedArticle.id, newComment);
      setSelectedArticle({
        ...selectedArticle,
        comments: [...(selectedArticle.comments || []), comment],
      });
      setNewComment('');
    } catch (error) {
      console.error('Erreur ajout commentaire :', error);
    }
  };

  // ✅ Créer un article
  const handleCreateArticle = async (e: React.FormEvent) => {
    e.preventDefault();
    if (isSubmitting) return;
    setIsSubmitting(true);

    console.group('🔧 Création d’article');
    console.log('📦 Formulaire :', createForm);

    // 🔴 Validation de base
    if (!createForm.title.trim()) {
      alert('❌ Titre obligatoire');
      setIsSubmitting(false);
      console.groupEnd();
      return;
    }
    if (!createForm.link.trim()) {
      alert('❌ Lien obligatoire');
      setIsSubmitting(false);
      console.groupEnd();
      return;
    }
    if (!createForm.feed) {
      alert('❌ Sélectionnez un flux');
      setIsSubmitting(false);
      console.groupEnd();
      return;
    }

    // 🔴 Validation de date
    const publishDateTime = `${createForm.published_date}:00Z`;
    const publishDate = new Date(publishDateTime);
    const now = new Date();
    if (publishDate > now) {
      const confirm = window.confirm(
        '⚠️ La date de publication est dans le futur. L’article ne sera pas visible avant cette date. Continuer ?'
      );
      if (!confirm) {
        setIsSubmitting(false);
        console.groupEnd();
        return;
      }
    }

    // ✅ Génère un GUID unique
    const guid = `frontend-${Date.now()}-${Math.random().toString(36).substr(2, 12)}-${crypto.randomUUID().slice(0, 8)}`;
    console.log('🔐 GUID généré :', guid);

    // ✅ Payload corrigé : utilise `url`, pas `link`
    const payload = {
      title: createForm.title.trim(),
      link: createForm.link.trim(), // ✅ `url` attendu par le backend
      description: createForm.description.trim() || null,
      content: createForm.content.trim() || null,
      content_type: createForm.content_type,
      image_url: createForm.image_url.trim() || null,
      audio_url: createForm.audio_url.trim() || null,
      video_url: createForm.video_url.trim() || null,
      author: createForm.author.trim() || null,
      author_email: createForm.author_email.trim() || null,
      author_url: createForm.author_url.trim() || null,
      published_date: publishDateTime,
      updated_date: null,
      feed: createForm.feed,
      categories: createForm.categories,
      status: createForm.status,
      language: createForm.language,
      tags: createForm.tags.tags.filter(Boolean), // nettoie les tags vides
      guid, // ✅ unique
    };

    console.log('📤 Envoi du payload :', payload);

    try {
      const newArticle = await createArticle(api)(payload);
      console.log('✅ Article créé avec succès :', newArticle);

      // ✅ Ajoute à la liste locale ou rafraîchit
      await fetchArticles(); // Meilleure garantie

      setShowCreateModal(false);
      resetForm();
      alert('✅ Article créé avec succès !');
    } catch (error: any) {
      console.error('❌ Erreur création article :', error);

      if (error.response?.status === 400) {
        const data = error.response.data;
        if (data.url?.includes('already exists') || data.guid?.includes('already exists')) {
          alert('❌ Un article avec ce lien ou GUID existe déjà.');
        } else {
          alert(`❌ Données invalides : ${JSON.stringify(data)}`);
        }
      } else if (error.response?.status === 500) {
        alert('❌ Erreur serveur. Vérifiez les logs backend.');
      } else {
        alert(`❌ Erreur réseau : ${error.message}`);
      }
    } finally {
      setIsSubmitting(false);
      console.groupEnd();
    }
  };

  const resetForm = () => {
    setCreateForm({
      title: '',
      link: '',
      description: '',
      content: '',
      content_type: 'html',
      image_url: '',
      audio_url: '',
      video_url: '',
      author: '',
      author_email: '',
      author_url: '',
      published_date: new Date().toISOString().slice(0, 16),
      updated_date: '',
      feed: '',
      categories: [],
      status: 'published',
      language: 'fr',
      tags: { tags: [] },
    });
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('fr-FR', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const sources = ['all', ...new Set(articles.map((a) => a.feed?.title).filter(Boolean))];
  const categories = ['all', ...new Set(articles.flatMap((a) => a.categories.map((c) => c.name)))];

  return (
    <div className={`min-h-screen transition-colors duration-200 ${darkMode ? 'bg-gray-900 text-white' : 'bg-gray-50 text-gray-900'}`}>
      {/* Modal de création */}
      {showCreateModal && (
        <div className="fixed inset-0 z-50 flex items-start justify-center sm:items-center bg-black/50">
          <div
            className={`w-full max-w-2xl max-h-[90vh] flex flex-col rounded-xl shadow-2xl overflow-hidden ${darkMode ? 'bg-gray-800' : 'bg-white'}`}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex justify-between items-center px-6 py-4 border-b border-gray-700">
              <h2 className="text-xl font-bold">Créer un article</h2>
              <button onClick={() => setShowCreateModal(false)} className="p-1">
                <X size={20} />
              </button>
            </div>

            <form onSubmit={handleCreateArticle} className="flex-1 overflow-y-auto px-6 py-4 space-y-4">
              <div>
                <label className="block text-sm font-medium mb-1">Titre *</label>
                <input
                  type="text"
                  value={createForm.title}
                  onChange={(e) => setCreateForm({ ...createForm, title: e.target.value })}
                  className="w-full p-2 border rounded-lg bg-transparent"
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">URL (lien) *</label>
                <input
                  type="url"
                  value={createForm.link}
                  onChange={(e) => setCreateForm({ ...createForm, link: e.target.value })}
                  className="w-full p-2 border rounded-lg bg-transparent"
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Flux *</label>
                <select
                  value={createForm.feed}
                  onChange={(e) => setCreateForm({ ...createForm, feed: e.target.value })}
                  className="w-full p-2 border rounded-lg bg-transparent"
                  required
                >
                  <option value="">Sélectionner un flux</option>
                  {feeds.map((f) => (
                    <option key={f.id} value={f.id}>
                      {f.title}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Catégories</label>
                <select
                  multiple
                  value={createForm.categories}
                  onChange={(e) =>
                    setCreateForm({
                      ...createForm,
                      categories: Array.from(e.target.selectedOptions, (o) => o.value),
                    })
                  }
                  className="w-full p-2 border rounded-lg bg-transparent"
                >
                  {categoriesList.map((cat) => (
                    <option key={cat.id} value={cat.id}>
                      {cat.name}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Date de publication *</label>
                <input
                  type="datetime-local"
                  value={createForm.published_date}
                  onChange={(e) => setCreateForm({ ...createForm, published_date: e.target.value })}
                  className="w-full p-2 border rounded-lg bg-transparent"
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Auteur</label>
                <input
                  type="text"
                  value={createForm.author}
                  onChange={(e) => setCreateForm({ ...createForm, author: e.target.value })}
                  className="w-full p-2 border rounded-lg bg-transparent"
                />
              </div>
              <div>
  <label className="block text-sm font-medium mb-1">Description</label>
  <textarea
    value={createForm.description}
    onChange={(e) => setCreateForm({ ...createForm, description: e.target.value })}
    className="w-full p-3 border rounded-lg bg-transparent resize-y min-h-24 max-h-40 focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
    placeholder="Décrivez brièvement l'article..."
    rows={4}
  />
</div>
              <div>
                <label className="block text-sm font-medium mb-1">Tags</label>
                <input
                  type="text"
                  value={createForm.tags.tags.join(', ')}
                  onChange={(e) =>
                    setCreateForm({
                      ...createForm,
                      tags: {
                        tags: e.target.value.split(',').map((t) => t.trim()).filter(Boolean),
                      },
                    })
                  }
                  className="w-full p-2 border rounded-lg bg-transparent"
                />
              </div>
            </form>

            <div className="flex gap-3 px-6 py-4 border-t border-gray-700 bg-gray-900/50">
              <button
                type="submit"
                disabled={isSubmitting}
                onClick={handleCreateArticle}
                className={`flex-1 bg-indigo-600 text-white py-2 rounded-lg hover:bg-indigo-700 transition-colors ${
                  isSubmitting ? 'opacity-70 cursor-not-allowed' : ''
                }`}
              >
                {isSubmitting ? (
                  <span className="flex items-center justify-center gap-2">
                    <svg className="animate-spin h-5 w-5" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path
                        className="opacity-75"
                        fill="currentColor"
                        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                      ></path>
                    </svg>
                    Création...
                  </span>
                ) : (
                  'Créer'
                )}
              </button>
              <button
                type="button"
                disabled={isSubmitting}
                onClick={() => !isSubmitting && setShowCreateModal(false)}
                className="flex-1 bg-gray-300 text-gray-800 py-2 rounded-lg hover:bg-gray-400 disabled:opacity-70"
              >
                Annuler
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Header */}
      <div className={`sticky top-0 z-10 ${darkMode ? 'bg-gray-800 border-gray-700' : 'bg-white border-gray-200'} border-b px-3 sm:px-6 py-4`}>
        <div className="flex items-center justify-between mb-4">
          <h1 className="text-xl sm:text-2xl font-bold">Articles</h1>
          <div className="flex items-center gap-3">
            <button
              onClick={() => setShowCreateModal(true)}
              className="flex items-center gap-2 bg-indigo-600 text-white px-4 py-2 rounded-lg hover:bg-indigo-700"
            >
              <Plus size={16} /> <span>Créer</span>
            </button>
            <button
              onClick={() => setDarkMode(!darkMode)}
              className={`p-2 rounded-lg ${darkMode ? 'bg-gray-700' : 'bg-gray-200'}`}
            >
              {darkMode ? <Sun size={20} /> : <Moon size={20} />}
            </button>
          </div>
        </div>

        <div className="relative mb-4">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
          <input
            type="text"
            placeholder="Rechercher..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className={`w-full pl-10 pr-4 py-3 rounded-lg border ${
              darkMode ? 'bg-gray-700 border-gray-600 text-white' : 'bg-white border-gray-300'
            }`}
          />
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-2 sm:gap-4">
          <select
            value={filterSource}
            onChange={(e) => setFilterSource(e.target.value)}
            className={`px-3 py-2 rounded-lg border ${
              darkMode ? 'bg-gray-700 border-gray-600' : 'bg-white border-gray-300'
            }`}
          >
            <option value="all">Toutes les sources</option>
            {sources.filter((s) => s !== 'all').map((source) => (
              <option key={source} value={source}>
                {source}
              </option>
            ))}
          </select>

          <select
            value={filterCategory}
            onChange={(e) => setFilterCategory(e.target.value)}
            className={`px-3 py-2 rounded-lg border ${
              darkMode ? 'bg-gray-700 border-gray-600' : 'bg-white border-gray-300'
            }`}
          >
            <option value="all">Toutes les catégories</option>
            {categories.filter((c) => c !== 'all').map((cat) => (
              <option key={cat} value={cat}>
                {cat}
              </option>
            ))}
          </select>

          <select
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
            className={`px-3 py-2 rounded-lg border ${
              darkMode ? 'bg-gray-700 border-gray-600' : 'bg-white border-gray-300'
            }`}
          >
            <option value="all">Tous les statuts</option>
            <option value="published">Publié</option>
            <option value="draft">Brouillon</option>
          </select>

          <button
            onClick={() => setFilterFavorites(!filterFavorites)}
            className={`flex items-center justify-center gap-2 px-3 py-2 rounded-lg col-span-1 sm:col-span-2 lg:col-span-1 ${
              filterFavorites ? 'bg-yellow-500 text-white' : darkMode ? 'bg-gray-700 text-white' : 'bg-white border border-gray-300'
            }`}
          >
            <Star size={16} fill={filterFavorites ? 'white' : 'none'} />
            <span>Favoris</span>
          </button>
        </div>
      </div>

      {/* Liste des articles */}
     <div className="px-3 sm:px-6 py-4">
  {loading ? (
    <div className="flex flex-col items-center justify-center py-12 space-y-4">
      <div className="w-10 h-10 border-4 border-indigo-500 border-t-transparent rounded-full animate-spin"></div>
      <p className={`text-sm ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>Chargement des articles...</p>
    </div>
  ) : filteredArticles.length === 0 ? (
    <div className="flex flex-col items-center justify-center py-12 text-center space-y-2">
      <svg
        className={`w-12 h-12 ${darkMode ? 'text-gray-600' : 'text-gray-300'}`}
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
      >
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth="1.5"
          d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
        />
      </svg>
      <h3 className={`font-medium ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>
        Aucun article trouvé
      </h3>
      <p className={`text-sm ${darkMode ? 'text-gray-500' : 'text-gray-500'}`}>
        {searchTerm || filterStatus !== 'all' || filterFavorites
          ? 'Aucun article ne correspond à vos filtres.'
          : 'Commencez par créer votre premier article.'}
      </p>
    </div>
  ) : (
    <>
      {/* Compteur */}
      <div className="mb-5 flex items-center justify-between">
        <span className={`text-sm font-medium ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>
          {filteredArticles.length} article{filteredArticles.length > 1 ? 's' : ''} trouvé{filteredArticles.length > 1 ? 's' : ''}
        </span>
        <span
          className={`text-xs px-2.5 py-1 rounded-full ${
            darkMode
              ? 'bg-indigo-900/50 text-indigo-300'
              : 'bg-indigo-100 text-indigo-700'
          }`}
        >
          {filterStatus !== 'all' ? filterStatus : 'tous'}
          {filterFavorites && ' + favoris'}
        </span>
      </div>

      {/* Liste des articles */}
      <div className="space-y-4">
        {filteredArticles.map((article) => (
          <article
            key={article.id}
            onClick={() => openArticleDetail(article.id)}
            className={`
              group relative p-5 sm:p-6 rounded-xl border transition-all duration-200 cursor-pointer
              transform hover:scale-[1.01] hover:shadow-md
              ${
                darkMode
                  ? 'bg-gray-800 border-gray-700 hover:bg-gray-750'
                  : 'bg-white border-gray-200 hover:bg-gray-50 shadow-sm'
              }
            `}
          >
            {/* En-tête */}
            <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-2 mb-3">
              <h3
                className={`
                  font-bold text-lg leading-tight group-hover:text-indigo-500 transition-colors
                  ${darkMode ? 'text-white' : 'text-gray-900'}
                `}
              >
                {article.title}
              </h3>
              {!article.is_read && (
                <span
                  className={`
                    w-2.5 h-2.5 rounded-full flex-shrink-0 mt-1
                    ${darkMode ? 'bg-blue-400' : 'bg-blue-500'}
                    shadow-inner
                  `}
                  title="Non lu"
                ></span>
              )}
            </div>

            {/* Métadonnées */}
            <div
              className={`
                flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-gray-500 mb-3
              `}
            >
              {article.author && (
                <>
                  <span>{article.author}</span>
                  <span className="text-gray-400">•</span>
                </>
              )}
              <span>{formatDate(article.published_date)}</span>
              <span className="text-gray-400">•</span>
              <span
                className={`
                  px-2 py-0.5 rounded text-xs font-medium
                  ${darkMode ? 'bg-gray-700 text-gray-300' : 'bg-gray-100 text-gray-700'}
                `}
              >
                {article.feed?.title}
              </span>
              {article.status === 'draft' && (
                <>
                  <span className="text-gray-400">•</span>
                  <span
                    className="px-2 py-0.5 rounded text-xs font-medium bg-yellow-100 text-yellow-700"
                  >
                    Brouillon
                  </span>
                </>
              )}
            </div>

            {/* Description */}
            {article.description ? (
              <p
                className={`
                  text-sm line-clamp-2 mb-4
                  ${darkMode ? 'text-gray-400' : 'text-gray-600'}
                `}
              >
                {article.description}
              </p>
            ) : (
              <p
                className={`
                  italic text-xs mb-4
                  ${darkMode ? 'text-gray-600' : 'text-gray-400'}
                `}
              >
                Aucune description disponible.
              </p>
            )}

            {/* Image optionnelle */}
            {article.image_url && (
              <div className="mb-4 rounded-lg overflow-hidden aspect-video max-h-40">
                <img
                  src={article.image_url}
                  alt={article.title}
                  className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                  loading="lazy"
                />
              </div>
            )}

            {/* Actions */}
            <div className="flex items-center justify-between">
              <div className="flex gap-3">
                {/* Bouton Lu/Non lu */}
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    toggleRead(article.id);
                  }}
                  className={`
                    flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium transition-colors
                    ${article.is_read
                      ? darkMode ? 'text-blue-400 hover:text-blue-300' : 'text-blue-600 hover:text-blue-700'
                      : darkMode ? 'bg-blue-500 text-white' : 'bg-blue-100 text-blue-800 hover:bg-blue-200'
                    }
                  `}
                >
                  {article.is_read ? <EyeOff size={14} /> : <Eye size={14} />}
                  <span>{article.is_read ? 'Non lu' : 'Lu'}</span>
                </button>

                {/* Bouton Favori */}
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    toggleFavorite(article.id);
                  }}
                  className={`
                    flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium transition-colors
                    ${article.is_favorite
                      ? 'text-yellow-500'
                      : darkMode ? 'text-gray-400 hover:text-gray-300' : 'text-gray-500 hover:text-gray-600'
                    }
                  `}
                >
                  <Star size={14} fill={article.is_favorite ? 'currentColor' : 'none'} />
                  <span>Favori</span>
                </button>
              </div>

              {/* Compteur de commentaires */}
              <div
                className={`
                  flex items-center gap-1.5 text-xs
                  ${darkMode ? 'text-gray-400' : 'text-gray-500'}
                `}
              >
                <MessageCircle size={14} />
                <span>{article.comment_count}</span>
              </div>
            </div>
          </article>
        ))}
      </div>
    </>
  )}
</div>
    </div>
  );
};

export default ArticleManagement;