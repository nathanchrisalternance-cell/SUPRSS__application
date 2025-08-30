import { AxiosInstance } from "axios";

export const getConversationMessages = (api: AxiosInstance) => async (conversationId: string) => {
  try {
    const response = await api.get(`/messaging/conversations/${conversationId}/messages/`);
    return response.data;
  } catch (error) {
    console.error("Error fetching conversation messages:", error.response?.data || error);
    throw error.response?.data || error;
  }
}; 