// src/api/feeds/index.ts
import { AxiosInstance } from "axios";

// === Types ===

export interface Feed {
  id: string;
  title: string;
  url: string;
  description: string | null;
  image_url: string | null;
  language: string;
  country: string;
  is_active: boolean;
  status: "active" | "error" | "updating" | "paused";
  last_fetch: string | null;
  next_fetch: string | null;
  articles_count: number;
  error_count: number;
  created_at: string;
  updated_at: string;
  source: {
    id: string;
    name: string;
    url: string;
   
  };
  category: {
    id: string;
    name: string;
    color: string;
  } | null;
  created_by: string;
  update_frequency: number; // minutes
  max_articles: number;
}

export interface FeedCreatePayload {
  title: string;           // required
  url: string;             // required
  description?: string;    // optional
  source: string;          // UUID, required
  category?: string;       // UUID, optional
  update_frequency?: number; // optional
  max_articles?: number;   // optional
}

export interface FeedUpdatePayload {
  title?: string;
  description?: string;
  category?: string;
  update_frequency?: number;
  max_articles?: number;
  is_active?: boolean;
}

export interface FeedValidationPayload {
  url: string;
}

export interface FeedValidationResult {
  status: "valid" | "invalid";
  feed_info: {
    title: string;
    description: string;
    link: string;
    language: string;
    image_url: string | null;
  };
}

export interface FeedDiscoveryPayload {
  url: string;
}

export interface DiscoveredFeed {
  url: string;
  title: string;
  description: string;
  type: string;
  priority: number;
}

export interface FeedDiscoveryResult {
  status: "success";
  discovered_feeds: DiscoveredFeed[];
  count: number;
}

export interface MyFeedsResponse {
  owned: Feed[];
  subscribed: Feed[];
  summary: {
    owned_count: number;
    subscribed_count: number;
    total_count: number;
  };
}

export interface FeedStats {
  total_feeds: number;
  active_feeds: number;
  error_feeds: number;
  total_articles: number;
  last_update: string;
  category_stats: Array<{
    'category__name': string;
    count: number;
  }>;
}

// === Fonctions API ===

/**
 * Lister tous les flux
 */
export const getFeeds = (api: AxiosInstance) => async (
  params?: Record<string, string | number>
) => {
  try {
    const response = await api.get<{ results: Feed[]; count: number }>(`/feeds/`, { params });
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la récupération des flux :", error);
    throw error;
  }
};

/**
 * Créer un nouveau flux
 */
export const createFeed = (api: AxiosInstance) => async (payload: FeedCreatePayload): Promise<Feed> => {
  try {
    const response = await api.post<Feed>(`/feeds/`, payload);
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la création du flux :", error);
    throw error;
  }
};

/**
 * Récupérer un flux par ID
 */
export const getFeedById = (api: AxiosInstance) => async (id: string): Promise<Feed> => {
  try {
    const response = await api.get<Feed>(`/feeds/${id}/`);
    return response.data;
  } catch (error) {
    console.error(`Erreur lors de la récupération du flux ${id} :`, error);
    throw error;
  }
};

/**
 * Mettre à jour un flux
 */
export const updateFeed = (api: AxiosInstance) => async (
  id: string,
  payload: FeedUpdatePayload
): Promise<Feed> => {
  try {
    const response = await api.patch<Feed>(`/feeds/${id}/`, payload);
    return response.data;
  } catch (error) {
    console.error(`Erreur lors de la mise à jour du flux ${id} :`, error);
    throw error;
  }
};

/**
 * Supprimer un flux
 */
export const deleteFeed = (api: AxiosInstance) => async (id: string): Promise<void> => {
  try {
    await api.delete(`/feeds/${id}/`);
  } catch (error) {
    console.error(`Erreur lors de la suppression du flux ${id} :`, error);
    throw error;
  }
};

/**
 * Forcer la mise à jour d'un flux
 */
export const updateFeedNow = (api: AxiosInstance) => async (id: string) => {
  try {
    const response = await api.post(`/feeds/${id}/update/`, {});
    return response.data;
  } catch (error) {
    console.error(`Erreur lors de la mise à jour du flux ${id} :`, error);
    throw error;
  }
};

/**
 * S'abonner à un flux
 */
export const subscribeToFeed = (api: AxiosInstance) => async (
  id: string,
  notifyOnNewArticles = true,
  autoMarkRead = false
) => {
  try {
    const response = await api.post(`/feeds/${id}/subscribe/`, {
      notify_on_new_articles: notifyOnNewArticles,
      auto_mark_read: autoMarkRead,
    });
    return response.data;
  } catch (error) {
    console.error(`Erreur lors de l'abonnement au flux ${id} :`, error);
    throw error;
  }
};

/**
 * Se désabonner d'un flux
 */
export const unsubscribeFromFeed = (api: AxiosInstance) => async (id: string) => {
  try {
    const response = await api.post(`/feeds/${id}/unsubscribe/`, {});
    return response.data;
  } catch (error) {
    console.error(`Erreur lors du désabonnement du flux ${id} :`, error);
    throw error;
  }
};

/**
 * Valider une URL de flux RSS
 */
export const validateFeedUrl = (api: AxiosInstance) => async (
  url: string
): Promise<FeedValidationResult> => {
  try {
    const response = await api.post<FeedValidationResult>(`/feeds/validate-url/`, { url });
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la validation de l'URL :", error);
    throw error;
  }
};

/**
 * Découvrir les flux RSS sur un site
 */
export const discoverFeeds = (api: AxiosInstance) => async (
  websiteUrl: string
): Promise<FeedDiscoveryResult> => {
  try {
    const response = await api.post<FeedDiscoveryResult>(`/feeds/discover/`, { url: websiteUrl });
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la découverte des flux :", error);
    throw error;
  }
};

/**
 * Récupérer les flux de l'utilisateur connecté
 */
export const getMyFeeds = (api: AxiosInstance) => async (): Promise<MyFeedsResponse> => {
  try {
    const response = await api.get<MyFeedsResponse>(`/feeds/my-feeds/`);
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la récupération de mes flux :", error);
    throw error;
  }
};

/**
 * Récupérer les statistiques des flux
 */
export const getFeedStats = (api: AxiosInstance) => async (): Promise<FeedStats> => {
  try {
    const response = await api.get<FeedStats>(`/feeds/stats/`);
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la récupération des statistiques des flux :", error);
    throw error;
  }
};
// src/api/feeds/index.ts
// src/api/feeds/index.ts
export * from './source';