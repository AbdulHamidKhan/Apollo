import axios from 'axios';

const API_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_URL,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const authService = {
  login: (username, password) => {
    // OAuth2 expects form-urlencoded data for login
    const params = new URLSearchParams();
    params.append('username', username);
    params.append('password', password);
    return api.post('/auth/login', params, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    });
  },
  register: (userData) => api.post('/auth/register', userData),
  getCurrentUser: () => api.get('/auth/me'),
  getBalance: () => api.get('/auth/me/balance'),
  logout: () => localStorage.removeItem('token'),
};

export const transferService = {
  sendMoney: (data) => api.post('/transfer', data),
};

export const requestService = {
  createRequest: (data) => api.post('/request', data),
  getRequests: () => api.get('/requests'),
  acceptRequest: (id) => api.post(`/request/${id}/accept`),
  declineRequest: (id) => api.post(`/request/${id}/decline`),
};

export const historyService = {
  getHistory: (limit = 20, offset = 0) => api.get(`/history?limit=${limit}&offset=${offset}`),
};

export default api;
