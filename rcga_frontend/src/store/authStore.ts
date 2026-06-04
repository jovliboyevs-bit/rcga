import { create } from 'zustand';
import { persist, createJSONStorage } from 'zustand/middleware';
import { User, AuthTokens } from '@/types/user';

interface AuthState {
  user: User | null;
  tokens: AuthTokens | null;
  isAuthenticated: boolean;
  setAuth: (tokens: AuthTokens) => void;
  refreshAccessToken: (accessToken: string) => void;
  updateUser: (user: User) => void;
  logout: () => void;
}

export const authStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      tokens: null,
      isAuthenticated: false,

      // Login bo'lganda ma'lumotlarni saqlash
      setAuth: (tokens) => set({
        tokens,
        user: tokens.user,
        isAuthenticated: true
      }),

      // Token muddati yangilanganda faqat access tokenni almashtirish
      refreshAccessToken: (newAccessToken) => set((state) => {
        if (!state.tokens) return state;
        return {
          tokens: { ...state.tokens, access: newAccessToken }
        };
      }),

      // Profil tahrirlansa user ma'lumotlarini yangilash
      updateUser: (user) => set({ user }),

      // Tizimdan chiqish
      logout: () => set({
        user: null,
        tokens: null,
        isAuthenticated: false
      }),
    }),
    {
      name: 'rcga-auth-storage', // localStorage kalit nomi
      storage: createJSONStorage(() => localStorage),
    }
  )
);