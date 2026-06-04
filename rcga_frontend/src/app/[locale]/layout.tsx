import { Inter } from 'next/font/google';
import { NextIntlClientProvider } from 'next-intl';
import { getMessages } from 'next-intl/server';
import QueryProvider from '@/components/providers/QueryProvider'; // Alohida Client Provider
import '@/app/globals.css';

const inter = Inter({ subsets: ['latin'] });

export default async function RootLayout({
  children,
  params
}: {
  children: React.ReactNode;
  params: Promise<{ locale: string }>;
}) {
  // 1. Next.js 15+ talabiga binoan paramsni await qilamiz
  const { locale } = await params;

  // 2. next-intl uchun tarjima xabarlarini serverda yuklaymiz
  const messages = await getMessages();

  return (
    <html lang={locale}>
      <body className={`${inter.className} min-h-screen bg-slate-50 text-slate-900`}>
        <NextIntlClientProvider messages={messages}>
          {/* TanStack Query endi brauzer tomonda xatosiz render bo'ladi */}
          <QueryProvider>
            <div className="relative flex flex-col min-h-screen">
              <main className="flex-1">
                {children}
              </main>
            </div>
          </QueryProvider>
        </NextIntlClientProvider>
      </body>
    </html>
  );
}