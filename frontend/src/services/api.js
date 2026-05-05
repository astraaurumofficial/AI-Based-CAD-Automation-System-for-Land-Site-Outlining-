import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
});

// Add token to requests if available
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const authApi = {
  login: (email, password) => api.post('/auth/login', { email, password }),
  register: (data) => api.post('/auth/register', data),
};

export const sitesApi = {
  list: () => api.get('/sites'),
  get: (id) => api.get(`/sites/${id}`),
  create: (data) => api.post('/sites', data),
  uploadSketch: (siteId, file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post(`/sites/${siteId}/upload-sketch`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  submitClarification: (siteId, answers) => api.post(`/sites/${siteId}/clarify`, { answers }),
  reprocess: (siteId) => api.post(`/sites/${siteId}/reprocess`),
  chat: (siteId, message) => api.post(`/sites/${siteId}/chat`, { message }),
};

export const regulationsApi = {
  list: () => api.get('/regulations'),
  listCategories: () => api.get('/regulations/categories'),
  get: (id) => api.get(`/regulations/${id}`),
};

export default api;
