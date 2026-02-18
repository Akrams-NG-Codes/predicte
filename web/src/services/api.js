import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export const endpoints = {
  // Auth
  auth: {
    login: (email, password) => api.post('/auth/login', { email, password }),
    register: (username, email, password) =>
      api.post('/auth/register', { username, email, password }),
    me: () => api.get('/auth/me'),
  },

  // Opportunities
  opportunities: {
    list: (minEdge = 0.05) => api.get('/opportunities/live', { params: { min_edge: minEdge } }),
    getOne: (id) => api.get(`/opportunities/${id}`),
    dismiss: (id) => api.post(`/opportunities/${id}/dismiss`),
    placeBet: (id, stake, odds) =>
      api.post(`/opportunities/${id}/place_bet`, {
        placed_odds: odds,
        stake,
        bookmaker: 'ValueBet',
      }),
  },

  // Bets
  bets: {
    list: () => api.get('/bets'),
    getOne: (id) => api.get(`/bets/${id}`),
    settle: (id, outcome, profitLoss) =>
      api.put(`/bets/${id}`, { outcome, profit_loss: profitLoss }),
  },

  // Matches
  matches: {
    list: () => api.get('/matches/upcoming'),
    live: () => api.get('/matches/live'),
    getOne: (id) => api.get(`/matches/${id}`),
  },

  // Analytics
  analytics: {
    roi: (days = 30) => api.get('/analytics/roi', { params: { days } }),
    modelPerformance: (version, days = 30) =>
      api.get(`/analytics/model-performance`, { params: { model_version: version, days } }),
    leagueStats: (leagueId) => api.get(`/analytics/league-stats`, { params: { league_id: leagueId } }),
  },
}

export default api
