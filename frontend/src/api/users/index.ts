import { AxiosInstance } from "axios";

export const getUserProfile = (api: AxiosInstance) => async () => {
  try {
    const response = await api.get(`/users/me/`);
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la récupération du profil utilisateur :", error.response?.data || error);
    throw error.response?.data || error;
  }
};

export const updateUserProfile = (api: AxiosInstance) => async (profileData: any) => {
  try {
    const response = await api.put(`/users/update_profile/`, profileData);
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la mise à jour du profil utilisateur :", error.response?.data || error);
    throw error.response?.data || error;
  }
};

export const changeUserPassword = (api: AxiosInstance) => async (passwordData: any) => {
  try {
    const response = await api.post(`/users/change_password/`, passwordData);
    return response.data;
  } catch (error) {
    console.error("Erreur lors du changement de mot de passe utilisateur :", error.response?.data || error);
    throw error.response?.data || error;
  }
}; 