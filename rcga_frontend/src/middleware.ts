import createMiddleware from 'next-intl/middleware';
import { locales, localePrefix } from './navigation'; // navigation.ts dagi konstantalarni ishlating

export default createMiddleware({
  // Qo'llab-quvvatlanadigan tillar ro'yxati
  locales: locales,

  // Agar til ko'rsatilmasa, standart til sifatida o'zbek tili
  defaultLocale: 'uz',

  // URL-da har doim til prefiksi bo'lishini ta'minlaydi
  localePrefix: localePrefix
});

export const config = {
  // Bu matcher tilla prefikslari va barcha ichki sahifalarni aniq tutib oladi
  // Statik fayllar (rasm, favicon va h.k.) ni filtrlash uchun mukammal variant:
  matcher: [
    // Barcha til prefikslarini tutadi
    '/',
    '/(uz|en|ru)/:path*',

    // _next papkasi va api-lardan tashqari hamma joyda ishlaydi
    '/((?!api|_next|_vercel|.*\\..*).*)'
  ]
};