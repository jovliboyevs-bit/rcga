'use client';
import { Link } from '../../navigation'; // next-intl navigation
import { useTranslations } from 'next-intl';
import { usePathname } from 'next/navigation';
import { cn } from '@/lib/utils';
import LanguageSwitcher from '../common/LanguageSwitcher';
import { authStore } from '@/store/authStore';

const Navbar = () => {
  const t = useTranslations('Navigation');
  const pathname = usePathname();
  const { isAuthenticated, user } = authStore();

  const navLinks = [
    { name: t('home'), href: '/' },
    { name: t('publications'), href: '/publications' },
    { name: t('events'), href: '/events' },
    { name: t('news'), href: '/news' },
    { name: t('institutions'), href: '/institutions' },
  ];

  return (
    <nav className="sticky top-0 z-50 w-full border-b bg-white/80 backdrop-blur-md">
      <div className="container mx-auto flex h-16 items-center justify-between px-4">
        <Link href="/" className="text-xl font-bold text-slate-900">
          RCGA<span className="text-blue-600">.Portal</span>
        </Link>

        <div className="hidden md:flex items-center gap-6">
          {navLinks.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className={cn(
                "text-sm font-medium transition-colors hover:text-blue-600",
                pathname.includes(link.href) && link.href !== '/' ? "text-blue-600" : "text-slate-600"
              )}
            >
              {link.name}
            </Link>
          ))}
        </div>

        <div className="flex items-center gap-4">
          <LanguageSwitcher />
          {isAuthenticated ? (
            <Link href="/dashboard" className="text-sm font-semibold bg-blue-600 text-white px-4 py-2 rounded-lg">
              {user?.first_name}
            </Link>
          ) : (
            <Link href="/auth/login" className="text-sm font-semibold text-slate-700 hover:text-blue-600">
              Login
            </Link>
          )}
        </div>
      </div>
    </nav>
  );
};

export default Navbar;