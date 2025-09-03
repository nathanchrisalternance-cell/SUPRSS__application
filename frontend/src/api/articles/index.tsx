// src/api/articles/index.ts
import { AxiosInstance } from "axios";

// === Types ===
export interface Article {
  id: string;
  title: string;
  description: string;
  content: string;
  url: string;
  image_url?: string;
  author?: string;
  published_date: string;
  created_at: string;
  updated_at: string;
  status: 'draft' | 'published' | 'archived';
  language: string;
  word_count: number;
  reading_time: number;
  view_count: number;
  like_count: number;
  dislike_count: number;
  share_count: number;
  comment_count: number;
  is_read: boolean;
  is_favorite: boolean;
  is_bookmarked: boolean;
  feed: {
    id: string;
    title: string;
  };
  categories: Array<{
    id: string;
    name: string;
  }>;
  tags: string[];
  user_interactions?: Array<{
    interaction_type: 'read' | 'like' | 'dislike' | 'favorite' | 'bookmark';
    value: boolean;
    created_at: string;
  }>;
}

export interface ArticleInteraction {
  id: string;
  user: string;
  article: string;
  interaction_type: 'read' | 'like' | 'dislike' | 'favorite' | 'bookmark';
  value: boolean;
  created_at: string;
  updated_at: string;
}

export interface ArticleComment {
  id: string;
  user: {
    id: string;
    username: string;
    first_name?: string;
    last_name?: string;
  };
  article: string;
  parent_comment?: string;
  content: string;
  is_public: boolean;
  is_moderated: boolean;
  created_at: string;
  updated_at: string;
  replies: ArticleComment[];
}

export interface ArticleShare {
  id: string;
  user: string;
  article: string;
  share_method: 'email' | 'social' | 'link';
  shared_to?: string;
  created_at: string;
}

export interface ArticleCollection {
  id: string;
  article: string;
  collection: {
    id: string;
    name: string;
    visibility: 'public' | 'private';
  };
  added_by: string;
  is_featured: boolean;
  added_at: string;
}

export interface ArticleSearchPayload {
  query?: string;
  feed?: string;
  category?: string;
  status?: string;
  language?: string;
  author?: string;
  date_from?: string;
  date_to?: string;
  ordering?: string;
  page?: number;
  page_size?: number;
}

export interface ArticleSearchResults {
  results: Article[];
  count: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface ArticleStats {
  total_articles: number;
  total_words: number;
  total_reading_time: number;
  average_reading_time: number;
  articles_by_status: Record<string, number>;
  articles_by_language: Record<string, number>;
  articles_by_feed: Record<string, number>;
  articles_by_category: Record<string, number>;
  recent_articles_count: number;
  popular_articles_count: number;
  top_feeds: Array<{ feed__title: string; count: number }>;
  top_categories: Array<{ categories__name: string; count: number }>;
  reading_trends: Array<{ date: string; count: number }>;
}

// === Fonctions API ===
/**
 * Lister les partages d'un article
 */
export const listShares = (api: AxiosInstance) => async (articleId: string): Promise<ArticleShare[]> => {
  try {
    const response = await api.get<ArticleShare[]>(`/articles/${articleId}/shares/`);
    return response.data;
  } catch (error) {
    console.error(`Erreur lors de la récupération des partages de l'article ${articleId} :`, error);
    throw error;
  }
};
/**
 * Créer un nouvel article
 */
export const createArticle = (api: AxiosInstance) => async (
  payload: {
    title: string;
    url: string;
    description?: string;
    content?: string;
    image_url?: string;
    author?: string;
    published_date?: string;
    feed: string;
    categories?: string[];
    tags?: string[];
    status?: 'draft' | 'published';
    language?: string;
  }
): Promise<Article> => {
  try {
    const response = await api.post<Article>('/articles/', payload);
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la création de l'article :", error);
    throw error;
  }
};
/**
 * Lister tous les articles (avec pagination, filtres, tri)
 */
export const getArticles = (api: AxiosInstance) => async (
  params?: Record<string, string | number>
): Promise<{ results: Article[]; count: number; page: number; total_pages: number }> => {
  try {
    const response = await api.get<{ results: Article[]; count: number; page: number; total_pages: number }>(
      `/articles/`,
      { params }
    );
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la récupération des articles :", error);
    throw error;
  }
};

/**
 * Récupérer un article par ID
 */
export const getArticleById = (api: AxiosInstance) => async (id: string): Promise<Article> => {
  try {
    const response = await api.get<Article>(`/articles/${id}/`);
    return response.data;
  } catch (error) {
    console.error(`Erreur lors de la récupération de l'article ${id} :`, error);
    throw error;
  }
};

/**
 * Marquer un article comme lu
 */
export const markAsRead = (api: AxiosInstance) => async (articleId: string) => {
  try {
    const response = await api.post(`/articles/${articleId}/mark_as_read/`, {});
    return response.data;
  } catch (error) {
    console.error(`Erreur lors du marquage comme lu de l'article ${articleId} :`, error);
    throw error;
  }
};

/**
 * Basculer le statut favori d'un article
 */
export const toggleFavorite = (api: AxiosInstance) => async (articleId: string) => {
  try {
    const response = await api.post(`/articles/${articleId}/toggle_favorite/`, {});
    return response.data;
  } catch (error) {
    console.error(`Erreur lors du basculement favori de l'article ${articleId} :`, error);
    throw error;
  }
};

/**
 * Ajouter/retirer un article des marque-pages
 */
export const bookmarkArticle = (api: AxiosInstance) => async (articleId: string) => {
  try {
    const response = await api.post(`/articles/${articleId}/bookmark/`, {});
    return response.data;
  } catch (error) {
    console.error(`Erreur lors du bookmark de l'article ${articleId} :`, error);
    throw error;
  }
};

/**
 * Aimer un article
 */
export const likeArticle = (api: AxiosInstance) => async (articleId: string) => {
  try {
    const response = await api.post(`/articles/${articleId}/like/`, {});
    return response.data;
  } catch (error) {
    console.error(`Erreur lors du like de l'article ${articleId} :`, error);
    throw error;
  }
};

/**
 * Ne pas aimer un article
 */
export const dislikeArticle = (api: AxiosInstance) => async (articleId: string) => {
  try {
    const response = await api.post(`/articles/${articleId}/dislike/`, {});
    return response.data;
  } catch (error) {
    console.error(`Erreur lors du dislike de l'article ${articleId} :`, error);
    throw error;
  }
};

/**
 * Recherche avancée d'articles
 */
export const searchArticles = (api: AxiosInstance) => async (
  payload: ArticleSearchPayload
): Promise<ArticleSearchResults> => {
  try {
    const response = await api.post<ArticleSearchResults>(`/articles/search/`, payload);
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la recherche d'articles :", error);
    throw error;
  }
};

/**
 * Récupérer les statistiques des articles
 */
export const getArticleStats = (api: AxiosInstance) => async (): Promise<ArticleStats> => {
  try {
    const response = await api.get<ArticleStats>(`/articles/stats/`);
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la récupération des statistiques :", error);
    throw error;
  }
};

/**
 * Exporter des articles
 */
export const exportArticles = (api: AxiosInstance) => async (payload: {
  format: 'json' | 'csv' | 'opml';
  include_content?: boolean;
  date_from?: string;
  date_to?: string;
  feeds?: string[];
  categories?: string[];
  status?: string;
}) => {
  try {
    const response = await api.post(`/articles/export/`, payload);
    return response.data;
  } catch (error) {
    console.error("Erreur lors de l'export des articles :", error);
    throw error;
  }
};

/**
 * Lister les commentaires d'un article
 */
export const getArticleComments = (api: AxiosInstance) => async (articleId: string) => {
  try {
    const response = await api.get<{ results: ArticleComment[] }>(`/articles/${articleId}/comments/`);
    return response.data.results;
  } catch (error) {
    console.error(`Erreur lors de la récupération des commentaires de l'article ${articleId} :`, error);
    throw error;
  }
};

/**
 * Ajouter un commentaire à un article
 */
export const addArticleComment = (api: AxiosInstance) => async (
  articleId: string,
  content: string,
  parentCommentId?: string
) => {
  try {
    const response = await api.post<ArticleComment>(`/articles/${articleId}/comments/`, {
      content,
      parent_comment: parentCommentId,
    });
    return response.data;
  } catch (error) {
    console.error(`Erreur lors de l'ajout d'un commentaire à l'article ${articleId} :`, error);
    throw error;
  }
};