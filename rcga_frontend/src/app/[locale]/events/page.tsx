'use client';
import { useEvents } from '@/hooks/useEvents';
import { useLocale, useTranslations } from 'next-intl';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent } from '@/components/ui/card';
import { MapPin, Calendar, Video } from 'lucide-react';

export default function EventsPage() {
  const locale = useLocale() as 'uz' | 'en' | 'ru';
  const { data, isLoading } = useEvents({ filter_type: 'upcoming' });

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-8">Yaqinda kutilayotgan tadbirlar</h1>

      <div className="space-y-4">
        {isLoading ? <p>Yuklanmoqda...</p> : data?.results.map((event) => (
          <Card key={event.id} className="hover:border-blue-500 transition-colors cursor-pointer">
            <CardContent className="p-6 flex flex-col md:flex-row justify-between items-center gap-4">
              <div className="flex gap-6 items-center">
                <div className="bg-blue-50 text-blue-600 p-4 rounded-xl text-center min-w-[80px]">
                  <span className="block text-2xl font-bold">
                    {new Date(event.event_date).getDate()}
                  </span>
                  <span className="text-xs uppercase">
                    {new Date(event.event_date).toLocaleString(locale, { month: 'short' })}
                  </span>
                </div>
                <div>
                  <Badge variant="outline" className="mb-2">{event.event_type}</Badge>
                  <h3 className="text-xl font-semibold">{event.title[locale]}</h3>
                  <div className="flex gap-4 mt-2 text-sm text-slate-500">
                    <span className="flex items-center gap-1"><Calendar size={14}/> {new Date(event.event_date).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</span>
                    {event.is_online ? (
                      <span className="flex items-center gap-1 text-green-600"><Video size={14}/> Online</span>
                    ) : (
                      <span className="flex items-center gap-1"><MapPin size={14}/> {event.location[locale]}</span>
                    )}
                  </div>
                </div>
              </div>
              <Button variant="outline">Batafsil</Button>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}