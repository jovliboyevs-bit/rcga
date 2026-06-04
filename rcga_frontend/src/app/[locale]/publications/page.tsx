'use client';
import { useState } from 'react';
import { usePublications } from '@/hooks/usePublications';
import PublicationCard from '@/components/publications/PublicationCard';
import { useTranslations } from 'next-intl';
import { Input } from '@/components/ui/input';
import { Skeleton } from '@/components/ui/skeleton';

export default function PublicationsPage() {
  const t = useTranslations('Publications');
  const [search, setSearch] = useState('');

  // Hook orqali backenddan ma'lumotlarni olish
  const { data, isLoading } = usePublications({ search });

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex flex-col md:flex-row justify-between items-center mb-8 gap-4">
        <h1 className="text-3xl font-bold text-slate-900">{t('title')}</h1>
        <div className="w-full md:w-72">
          <Input
            placeholder={t('search_placeholder')}
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
      </div>

      {isLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <Skeleton key={i} className="h-[350px] w-full rounded-xl" />
          ))}
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {data?.results.map((item) => (
              <PublicationCard key={item.id} item={item} />
            ))}
          </div>

          {data?.results.length === 0 && (
            <div className="text-center py-20 text-slate-500">
              {t('no_results')}
            </div>
          )}
        </>
      )}
    </div>
  );
}