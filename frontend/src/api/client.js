import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

const apiClient = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 🔥 Interceptor con logs
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    console.log('🔑 Token presente:', !!token);
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
      console.log('📤 Authorization header agregado');
    }
    console.log('📤 Método:', config.method?.toUpperCase());
    console.log('📤 URL:', config.url);
    console.log('📤 Data:', config.data);
    return config;
  },
  (error) => {
    console.error('❌ Error en request interceptor:', error);
    return Promise.reject(error);
  }
);

// 🔥 Interceptor de respuesta con logs
apiClient.interceptors.response.use(
  (response) => {
    console.log('📥 Status:', response.status);
    console.log('📥 Data:', response.data);
    return response;
  },
  (error) => {
    console.error('❌ Error Status:', error.response?.status);
    console.error('❌ Error Data:', error.response?.data);
    console.error('❌ Error Config:', error.config);
    if (error.response?.status === 401) {
      console.log('🔒 Token expirado, redirigiendo a login');
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default apiClient;