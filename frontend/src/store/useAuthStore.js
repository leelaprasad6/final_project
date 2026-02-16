import { create } from 'zustand';
import { authAPI } from '../services/api';

const useAuthStore = create((set) => ({
  user: null,
  isAuthenticated: false,
  isLoading: true,
  needsAssessment: false,

  login: async (username, password) => {
    try {
      const res = await authAPI.login(username, password);
      set({ 
        user: res.data.user, 
        isAuthenticated: true,
        needsAssessment: res.data.needs_assessment
      });
      return { success: true };
    } catch (error) {
      return { success: false, error: error.response?.data?.error || 'Login failed' };
    }
  },

  register: async (username, password) => {
    try {
      const res = await authAPI.register(username, password);
      set({ 
        user: res.data.user, 
        isAuthenticated: true,
        needsAssessment: true
      });
      return { success: true };
    } catch (error) {
      return { success: false, error: error.response?.data?.error || 'Registration failed' };
    }
  },

  logout: async () => {
    await authAPI.logout();
    set({ user: null, isAuthenticated: false, needsAssessment: false });
  },

  checkAuth: async () => {
    try {
      const res = await authAPI.status();
      if (res.data.authenticated) {
        set({ 
          user: { id: res.data.user_id, username: res.data.username }, 
          isAuthenticated: true,
          isLoading: false
        });
      } else {
        set({ isLoading: false });
      }
    } catch {
      set({ isLoading: false });
    }
  },

  setNeedsAssessment: (value) => set({ needsAssessment: value }),
}));

export default useAuthStore;
