import { QueryClient } from '@tanstack/react-query';

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60 * 5, // Ma'lumotlar 5 daqiqa davomida "yangi" hisoblanadi
      gcTime: 1000 * 60 * 30,    // Keshda 30 daqiqa saqlanadi
      refetchOnWindowFocus: false, // Brauzer oynasiga qaytganda qayta so'rov urmaydi
      retry: 1, // Xatolik bo'lsa, faqat 1 marta qayta urib ko'radi
    },
  },
});