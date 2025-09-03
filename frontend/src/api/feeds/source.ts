// src/api/feeds/sources.ts
import { AxiosInstance } from "axios";

export interface FeedSource {
  id: string;
  name: string;
  url: string;
  description: string | null;
  language: string | null;
  country: string | null;
  timezone: string | null;
  is_active: boolean;
  last_checked: string | null;
  created_at: string;
  updated_at: string;
}

export interface FeedSourceCreatePayload {
  name: string;
  url: string;
  description?: string;
  language?: string;
  country?: string;
  timezone?: string;
  is_active?: boolean;
}

/**
 * Créer une nouvelle source
 */
export const createFeedSource = (api: AxiosInstance) => async (
  payload: FeedSourceCreatePayload
): Promise<FeedSource> => {
  try {
    const response = await api.post<FeedSource>("/sources/", payload);
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la création de la source :", error);
    throw error;
  }
};

/**
 * Lister toutes les sources
 */
export const getFeedSources = (api: AxiosInstance) => async (): Promise<FeedSource[]> => {
  try {
    const response = await api.get<{ results: FeedSource[] }>("/sources/");
    return response.data.results || [];
  } catch (error) {
    console.error("Erreur lors du chargement des sources :", error);
    throw error;
  }
};
