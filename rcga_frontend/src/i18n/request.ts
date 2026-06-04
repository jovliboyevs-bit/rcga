import { getRequestConfig } from 'next-intl/server';
import { locales } from '../navigation';

export default getRequestConfig(async ({ requestLocale }) => {
  let locale = await requestLocale;

  // Agar til qo'llab-quvvatlanmasa, standart tilga qaytaramiz
  if (!locale || !locales.includes(locale as any)) {
    locale = 'uz';
  }

  return {
    locale,
    messages: (await import(`../messages/${locale}.json`)).default
  };
});