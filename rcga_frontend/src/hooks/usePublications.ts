import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { Publication, PaginatedResponse } from '@/types/publication';

interface FilterParams {
  category?: string;
  language?: string;
  resource_type?: string;
  search?: string;
  page?: number;
}

export const usePublications = (filters: FilterParams) => {
  return useQuery({
    queryKey: ['publications', filters],
    queryFn: async () => {
      const { data } = await api.get<PaginatedResponse<Publication>>('/publications/', {
        params: filters,
      });
      return data;
    },
  });
};

export const usePublicationDetail = (id: string) => {
  return useQuery({
    queryKey: ['publication', id],
    queryFn: async () => {
      const { data } = await api.get<Publication>(`/publications/${id}/`);
      return data;
    },
    enabled: !!id, // Faqat ID bor bo'lsagina so'rov yuboriladi
  });
};