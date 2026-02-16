import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:5000/api',
  withCredentials: true,
  headers: { 'Content-Type': 'application/json' },
});

export const authAPI = {
  register: (username, password) => api.post('/auth/register', { username, password }),
  login: (username, password) => api.post('/auth/login', { username, password }),
  logout: () => api.post('/auth/logout'),
  status: () => api.get('/auth/status'),
};

export const assessmentAPI = {
  start: () => api.post('/assessment/start'),
  next: () => api.post('/assessment/next'),
  submit: (answer, time_taken) => api.post('/assessment/submit', { answer, time_taken }),
  complete: () => api.post('/assessment/complete'),
};

export const quizAPI = {
  start: (subject) => api.post('/quiz/start', { subject }),
  next: () => api.post('/quiz/next'),
  submit: (answer, time_taken) => api.post('/quiz/submit', { answer, time_taken }),
  end: () => api.post('/quiz/end'),
};

export const analyticsAPI = {
  overview: () => api.get('/analytics/overview'),
};

export const recommendationsAPI = {
  get: () => api.get('/recommendations'),
};

export default api;
