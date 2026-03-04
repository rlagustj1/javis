import { create } from 'zustand';

// User structure is returned by backend: { id, email, name, role }
export const useAuthStore = create((set) => ({
    user: null,
    token: localStorage.getItem('cb_token') || null,
    isAuthenticated: !!localStorage.getItem('cb_token'),
    login: (userData, token) => {
        localStorage.setItem('cb_token', token);
        set({ user: userData, token, isAuthenticated: true });
    },
    logout: () => {
        localStorage.removeItem('cb_token');
        set({ user: null, token: null, isAuthenticated: false });
    },
    setUser: (userData) => set({ user: userData }),
}));
