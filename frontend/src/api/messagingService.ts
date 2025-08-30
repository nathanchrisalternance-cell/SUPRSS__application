import axios from "axios";

const API_URL = "http://localhost:8000/api/v1"; // backend local

export async function getConversationMessages(conversationId: string) {
  try {
    const response = await axios.get(`${API_URL}/messaging/conversations/${conversationId}/messages/`);
    return response.data;
  } catch (error) {
    console.error("Error fetching conversation messages:", error.response?.data || error);
    throw error.response?.data || error;
  }
} 