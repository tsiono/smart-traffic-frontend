import { create } from 'zustand';

interface User {
  name: string;
  email: string;
  role: 'admin' | 'operator' | 'planner';
}

interface AuthState {
  isAuthenticated: boolean;
  token: string | null;
  user: User | null;
  login: (token: string, user: User) => void;
  logout: () => void;
  fetchCurrentUser: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  isAuthenticated: false, // Default to false to show login page
  token: null,
  user: null,
  login: (token, user) => set({ isAuthenticated: true, token, user }),
  logout: () => set({ isAuthenticated: false, token: null, user: null }),
  fetchCurrentUser: async () => {
    // Mock implementation
    set({ user: { name: 'Admin User', email: 'admin@example.com', role: 'admin' } });
  },
}));
