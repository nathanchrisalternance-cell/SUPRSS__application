import { AxiosInstance } from "axios";

export const registerUser = (api: AxiosInstance) => async (userData: any) => {
  try {
    const response = await api.post(`/auth/register/`, userData);
    return response.data;
  } catch (error) {
    console.error("Erreur lors de l'inscription :", error.response?.data || error);
    throw error.response?.data || error;
  }
};

export const loginUser = (api: AxiosInstance) => async (credentials: any) => {
  try {
    const response = await api.post(`/auth/login/`, credentials);
    console.log(response.data);
    const { access, refresh } = response.data.tokens; 
    console.log(response.data.tokens);
    console.log(access);
    console.log(refresh);
    localStorage.setItem("authToken", access);
    localStorage.setItem("refreshToken", refresh);
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la connexion :", error.response?.data || error);
    throw error.response?.data || error;
  }
};

export const refreshToken = (api: AxiosInstance) => async () => {
  try {
    const refreshToken = localStorage.getItem("refreshToken");
    if (!refreshToken) {
      throw new Error("No refresh token found");
    }
    const response = await api.post(`/token/refresh/`, { refresh: refreshToken });
    const { access } = response.data;
    localStorage.setItem("authToken", access);
    return access;
  } catch (error) {
    console.error("Erreur lors du rafraîchissement du jeton :", error.response?.data || error);
    localStorage.removeItem("authToken");
    localStorage.removeItem("refreshToken");
    throw error.response?.data || error;
  }
};

export const logoutUser = (api: AxiosInstance) => async () => {
  try {
    const refreshToken = localStorage.getItem("refreshToken");
    if (refreshToken) {
      await api.post(`/token/blacklist/`, { refresh: refreshToken });
    }
    localStorage.removeItem("authToken");
    localStorage.removeItem("refreshToken");
  } catch (error) {
    console.error("Erreur lors de la déconnexion :", error.response?.data || error);
    localStorage.removeItem("authToken");
    localStorage.removeItem("refreshToken");
    throw error.response?.data || error;
  }
};

export const requestEmailVerification = (api: AxiosInstance) => async (email: string) => {
  try {
    const response = await api.post(`/auth/request_verification/`, { email });
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la demande de vérification d'email :", error.response?.data || error);
    throw error.response?.data || error;
  }
};

export const verifyEmail = (api: AxiosInstance) => async (token: string) => {
  try {
    const response = await api.post(`/auth/verify_email/`, { token });
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la vérification d'email :", error.response?.data || error);
    throw error.response?.data || error;
  }
};

export const requestPasswordReset = (api: AxiosInstance) => async (email: string) => {
  try {
    const response = await api.post(`/auth/request_password_reset/`, { email });
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la demande de réinitialisation de mot de passe :", error.response?.data || error);
    throw error.response?.data || error;
  }
};

export const confirmPasswordReset = (api: AxiosInstance) => async (token: string, new_password: string) => {
  try {
    const response = await api.post(`/auth/confirm_password_reset/`, { token, new_password });
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la confirmation de réinitialisation de mot de passe :", error.response?.data || error);
    throw error.response?.data || error;
  }
}; 