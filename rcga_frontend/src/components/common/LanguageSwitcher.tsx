'use client';
import { useLocale } from 'next-intl';
import { useRouter, usePathname } from 'next/navigation';

const LanguageSwitcher = () => {
  const locale = useLocale();
  const router = useRouter();
  const pathname = usePathname();

  const handleLanguageChange = (newLocale: string) => {
    const newPath = pathname.replace(`/${locale}`, `/${newLocale}`);
    router.push(newPath);
  };

  return (
    <div className="flex items-center gap-2">
      {['uz', 'en', 'ru'].map((l) => (
        <button
          key={l}
          onClick={() => handleLanguageChange(l)}
          className={`text-xs font-bold uppercase p-1 px-2 rounded ${
            locale === l ? 'bg-blue-600 text-white' : 'text-slate-500 hover:bg-slate-100'
          }`}
        >
          {l}
        </button>
      ))}
    </div>
  );
};

export default LanguageSwitcher;