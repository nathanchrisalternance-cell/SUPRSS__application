import { AxiosInstance } from "axios";

export interface FeedCategory {
  id: string;
  name: string;
  slug: string;
  description?: string;
  color?: string;
  icon?: string;
  parent?: string;
  parent_name?: string;
  created_by?: string;
  created_by_username?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  children_count: number;
  feeds_count: number;
  full_path: string;
}

export interface FeedCollection {
  id: string;
  name: string;
  slug: string;
  description?: string;
  color?: string;
  icon?: string;
  created_by?: string;
  created_by_username?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  feeds_count: number;
}

export const categoriesApi = {
  // 🔹 Récupérer les catégories
  getCategories: async (api: AxiosInstance): Promise<FeedCategory[]> => {
    try {
      const response = await api.get("/categories/");
      return Array.isArray(response.data)
        ? response.data
        : response.data.results || [];
    } catch (error: any) {
      console.error("Erreur lors du chargement des catégories :", error.response?.data || error);
      if (error.response?.status === 401) {
        throw new Error("⏳ Session expirée. Veuillez vous reconnecter.");
      } else if (error.response?.status === 403) {
        throw new Error("🚫 Vous n'avez pas la permission d'accéder aux catégories.");
      } else {
        throw new Error("⚠️ Impossible de charger les catégories. Vérifiez votre connexion.");
      }
    }
  },

  // 🔹 Créer une nouvelle catégorie
  createCategory: async (
    api: AxiosInstance,
    payload: {
      name: string;
      description?: string;
      color?: string;
      icon?: string;
      parent?: string;
      is_active?: boolean;
    }
  ): Promise<FeedCategory> => {
    try {
      const slug = payload.name
        .toLowerCase()
        .trim()
        .replace(/[^a-z0-9]+/g, "-")
        .replace(/^-+|-+$/g, "");

      const response = await api.post("/categories/", {
        ...payload,
        slug,
        is_active: payload.is_active ?? true,
      });

      return response.data;
    } catch (error: any) {
      console.error("Erreur lors de la création de la catégorie :", error.response?.data || error);
      const errorMessage =
        error.response?.data?.message ||
        Object.values(error.response?.data || {}).join(", ") ||
        "❌ Erreur lors de la création de la catégorie. Vérifiez les champs et réessayez.";
      throw new Error(errorMessage);
    }
  },

  // 🔹 Mettre à jour une catégorie (utilisation de PATCH pour update partiel)
  updateCategory: async (
    api: AxiosInstance,
    id: string,
    payload: {
      name?: string;
      description?: string;
      color?: string;
      icon?: string;
      is_active?: boolean;
    }
  ): Promise<FeedCategory> => {
    try {
      // Recalculer le slug si le nom est modifié
      let slug: string | undefined;
      if (payload.name) {
        slug = payload.name
          .toLowerCase()
          .trim()
          .replace(/[^a-z0-9]+/g, "-")
          .replace(/^-+|-+$/g, "");
      }

      const response = await api.patch(`/categories/${id}/`, {
        ...payload,
        slug,
      });

      return response.data;
    } catch (error: any) {
      console.error("Erreur lors de la mise à jour de la catégorie :", error.response?.data || error);
      if (error.response?.status === 403) {
        throw new Error("🚫 Vous n’avez pas la permission de modifier cette catégorie.");
      }
      const errorMessage =
        error.response?.data?.message ||
        Object.values(error.response?.data || {}).join(", ") ||
        "❌ Erreur lors de la mise à jour de la catégorie. Vérifiez les champs et réessayez.";
      throw new Error(errorMessage);
    }
  },

  // 🔹 Supprimer une catégorie
  deleteCategory: async (api: AxiosInstance, id: string): Promise<void> => {
    try {
      await api.delete(`/categories/${id}/`);
    } catch (error: any) {
      console.error("Erreur lors de la suppression de la catégorie :", error.response?.data || error);
      if (error.response?.status === 404) {
        throw new Error("❌ Catégorie introuvable ou déjà supprimée.");
      } else if (error.response?.status === 403) {
        throw new Error("🚫 Vous n’avez pas la permission de supprimer cette catégorie.");
      } else {
        throw new Error("⚠️ Impossible de supprimer la catégorie. Vérifiez votre connexion.");
      }
    }
  },

  // 🔹 Récupérer les collections d'une catégorie
  getCollections: async (api: AxiosInstance, categoryId: string): Promise<FeedCollection[]> => {
    try {
      const response = await api.get(`/categories/${categoryId}/collections/`);
      return Array.isArray(response.data)
        ? response.data
        : response.data.results || [];
    } catch (error: any) {
      console.error("Erreur lors du chargement des collections :", error.response?.data || error);
      if (error.response?.status === 401) {
        throw new Error("⏳ Session expirée. Veuillez vous reconnecter.");
      } else if (error.response?.status === 403) {
        throw new Error("🚫 Vous n'avez pas la permission d'accéder aux collections.");
      } else {
        throw new Error("⚠️ Impossible de charger les collections. Vérifiez votre connexion.");
      }
    }
  },
};