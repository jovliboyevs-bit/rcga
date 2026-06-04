import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { Event, PaginatedResponse } from '@/types/event';

interface EventFilters {
  filter_type?: 'upcoming' | 'past' | 'monthly';
  year?: number;
  month?: number;
  page?: number;
}

export const useEvents = (filters: EventFilters) => {
  return useQuery({
    queryKey: ['events', filters],
    queryFn: async () => {
      const { data } = await api.get<PaginatedResponse<Event>>('/events/', {
        params: filters,
      });
      return data;
    },
  });
};