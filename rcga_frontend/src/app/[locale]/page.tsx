import { useTranslations } from 'next-intl';
import { Button } from '@/components/ui/button';
import { Link } from '../../navigation';

export default function HomePage() {
  const t = useTranslations('Navigation');

  return (
    <div className="flex flex-col items-center justify-center min-h-[70vh] text-center px-4">
      <h1 className="text-5xl md:text-7xl font-extrabold text-slate-900 mb-6">
        RCGA <span className="text-blue-600">Global Knowledge Hub</span>
      </h1>
      <p className="max-w-2xl text-lg text-slate-600 mb-10">
        O'zbekistonning eng yirik ilmiy resurslari, tadbirlari va xalqaro hamkorlik platformasi.
        Ilm-fan rivojiga birga hissa qo'shing.
      </p>
      <div className="flex gap-4">
        <Button size="lg" className="bg-blue-600" asChild>
          <Link href="/publications">Kutubxonaga o'tish</Link>
        </Button>
        <Button size="lg" variant="outline" asChild>
          <Link href="/events">Tadbirlarni ko'rish</Link>
        </Button>
      </div>
    </div>
  );
}