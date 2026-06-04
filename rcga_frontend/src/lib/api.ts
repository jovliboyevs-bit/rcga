import axios from 'axios';
import { authStore } from '@/store/authStore';

// 🌐 Django backend lokal yoki docker porti
const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000/api/v1';

export const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 🔒 Request Interceptor: Har bir so'rovga Access Tokenni biriktirish
api.interceptors.request.use(
  (config) => {
    const tokens = authStore.getState().tokens;
    if (tokens?.access && config.headers) {
      config.headers.Authorization = `Bearer ${tokens.access}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// 🔄 Response Interceptor: 401 Unauthorized bo'lganda tokenni avtomatik refresh qilish
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      const { tokens, refreshAccessToken, logout } = authStore.getState();

      if (tokens?.refresh) {
        try {
          // Backend token-refresh endpointiga murojaat
          const response = await axios.post(`${API_URL}/auth/token/refresh/`, {
            refresh: tokens.refresh,
          });

          const newAccess = response.data.access;
          refreshAccessToken(newAccess);

          originalRequest.headers.Authorization = `Bearer ${newAccess}`;
          return api(originalRequest);
        } catch (refreshError) {
          logout(); // Refresh ham eskirgan bo'lsa, tizimdan chiqarib yuboramiz
          return Promise.reject(refreshError);
        }
      }
    }
    return Promise.reject(error);
  }
);