import { Publication } from '@/types/publication';
import { useLocale, useTranslations } from 'next-intl';
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Eye, Download, Calendar } from 'lucide-react';
import { Link } from '@/navigation';

interface Props {
  item: Publication;
}

const PublicationCard = ({ item }: Props) => {
  const locale = useLocale() as 'uz' | 'en' | 'ru';
  const t = useTranslations('Publications');

  // Sening backenddan keladigan MultiLang JSON ma'lumotini olish
  const title = item.title[locale] || item.title['en'];
  const category = item.category_name[locale] || item.category_name['en'];

  return (
    <Card className="overflow-hidden transition-all hover:shadow-lg">
      <div className="aspect-video w-full bg-slate-100 relative">
        {item.thumbnail ? (
          <img src={item.thumbnail} alt={title} className="object-cover w-full h-full" />
        ) : (
          <div className="flex items-center justify-center h-full text-slate-400">No Image</div>
        )}
        <Badge className="absolute top-2 right-2 bg-blue-600">
          {item.resource_type}
        </Badge>
      </div>

      <CardHeader className="p-4">
        <p className="text-xs font-semibold text-blue-600 uppercase">{category}</p>
        <CardTitle className="text-lg line-clamp-2 hover:text-blue-600 transition-colors">
          <Link href={`/publications/${item.id}`}>{title}</Link>
        </CardTitle>
      </CardHeader>

      <CardContent className="px-4 pb-2">
        <p className="text-sm text-slate-500">{item.author_name}</p>
      </CardContent>

      <CardFooter className="p-4 pt-0 flex justify-between text-slate-400 text-xs">
        <div className="flex items-center gap-3">
          <span className="flex items-center gap-1"><Eye size={14} /> {item.views_count}</span>
          <span className="flex items-center gap-1"><Download size={14} /> {item.downloads_count}</span>
        </div>
        <span className="flex items-center gap-1">
          <Calendar size={14} /> {new Date(item.created_at).toLocaleDateString()}
        </span>
      </CardFooter>
    </Card>
  );
};

export default PublicationCard;