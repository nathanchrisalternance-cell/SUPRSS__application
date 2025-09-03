import axios, { AxiosInstance, AxiosError, AxiosRequestConfig } from "axios";
import { refreshToken as authRefreshToken } from './auth'; // Import auth functions

const API_URL = "http://localhost:8000/api/v1";

const api = axios.create({
  baseURL: API_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// A flag to prevent multiple refresh token requests at once
let isRefreshing = false;
// A queue to hold requests while token is being refreshed
let failedQueue: { resolve: (value?: unknown) => void; reject: (reason?: any) => void; config: AxiosRequestConfig; }[] = [];

const processQueue = (error: AxiosError | null, token: string | null = null) => {
  failedQueue.forEach(prom => {
    if (error) {
      prom.reject(error);
    } else {
      prom.resolve(api(prom.config));
    }
  });
  failedQueue = [];
};

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("authToken");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

api.interceptors.response.use(
  (response) => {
    return response;
  },
  async (error: AxiosError) => {
    const originalRequest = error.config as AxiosRequestConfig & { _retry?: boolean };

    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        return new Promise(function(resolve, reject) {
          failedQueue.push({ resolve, reject, config: originalRequest });
        })
          .then((token) => {
            originalRequest.headers = originalRequest.headers || {};
            originalRequest.headers.Authorization = `Bearer ${token}`;
            return api(originalRequest);
          })
          .catch((err) => {
            return Promise.reject(err);
          });
      }

      originalRequest._retry = true;
      isRefreshing = true;

      return new Promise(async (resolve, reject) => {
        try {
          const newAccessToken = await authRefreshToken(api)(); // Call refreshToken function
          localStorage.setItem("authToken", newAccessToken);
          api.defaults.headers.common.Authorization = `Bearer ${newAccessToken}`;
          processQueue(null, newAccessToken);
          originalRequest.headers = originalRequest.headers || {};
          originalRequest.headers.Authorization = `Bearer ${newAccessToken}`;
          resolve(api(originalRequest));
        } catch (refreshError: any) {
          processQueue(refreshError);
          localStorage.removeItem("authToken");
          localStorage.removeItem("refreshToken");
          // Redirect to login or show a message
          console.log("Refresh token failed, redirecting to login...");
          // window.location.href = "/login"; 
          reject(refreshError);
        } finally {
          isRefreshing = false;
        }
      });
    }

    return Promise.reject(error);
  }
);

export default api;

export * as auth from './auth';
export * as users from './users';
export * as preferences from './preferences';
export * as messaging from './messaging'; 
export * as articles from './articles';