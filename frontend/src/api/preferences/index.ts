import { AxiosInstance } from "axios";

export const getUserPreferences = (api: AxiosInstance) => async () => {
  try {
    const response = await api.get(`/preferences/my_preferences/`);
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la récupération des préférences utilisateur :", error.response?.data || error);
    throw error.response?.data || error;
  }
}; 