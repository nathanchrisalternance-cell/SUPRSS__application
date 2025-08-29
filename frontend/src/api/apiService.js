import axios from "axios";

const API_URL = "http://localhost:8000/api/v1"; // backend local

export async function registerUser(userData) {
  try {
    const response = await axios.post(`${API_URL}/auth/register/`, userData);
    return response.data;
  } catch (error) {
    console.error("Erreur lors de l'inscription :", error.response?.data || error);
    throw error.response?.data || error;
  }
}
