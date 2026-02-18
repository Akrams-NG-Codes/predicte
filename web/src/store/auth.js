import { create } from 'zustand'
import api from '../services/api'

export const useAuthStore = create((set) => ({
  user: null,
  token: localStorage.getItem('token'),
  loading: false,
  error: null,

  login: async (email, password) => {
    set({ loading: true, error: null })
    try {
      const response = await api.post('/auth/login', {
        email,
        password,
      })
      const { access_token, user_id, username } = response.data
      localStorage.setItem('token', access_token)
      set({
        token: access_token,
        user: { id: user_id, username, email },
        loading: false,
      })
      return true
    } catch (error) {
      set({
        error: error.response?.data?.detail || 'Login failed',
        loading: false,
      })
      return false
    }
  },

  register: async (username, email, password) => {
    set({ loading: true, error: null })
    try {
      await api.post('/auth/register', {
        username,
        email,
        password,
      })
      set({ loading: false })
      return true
    } catch (error) {
      set({
        error: error.response?.data?.detail || 'Registration failed',
        loading: false,
      })
      return false
    }
  },

  logout: () => {
    localStorage.removeItem('token')
    set({ token: null, user: null })
  },

  fetchUser: async () => {
    try {
      const response = await api.get('/auth/me')
      set({ user: response.data })
    } catch (error) {
      set({ token: null, user: null })
    }
  },
}))
