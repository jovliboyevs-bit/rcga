from django.db.models import Count, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone
from datetime import timedelta
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.users.permissions import IsAdmin


class PublicStatsView(APIView):
    """
    GET /api/v1/stats/public/
    Bosh sahifa uchun umumiy raqamlar.
    Hamma ko'ra oladi.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        from apps.users.models import User
        from apps.publications.models import Publication
        from apps.events.models import Event
        from apps.institutions.models import Institution, Country

        return Response({
            'users_count':        User.objects.filter(is_active=True).count(),
            'publications_count': Publication.objects.filter(status='published').count(),
            'institutions_count': Institution.objects.filter(is_active=True).count(),
            'countries_count':    Country.objects.count(),
            'events_count':       Event.objects.filter(is_published=True).count(),
            'downloads_total':    Publication.objects.filter(
                status='published'
            ).aggregate(total=Sum('downloads_count'))['total'] or 0,
        })


class AdminDashboardView(APIView):
    """
    GET /api/v1/stats/admin/dashboard/
    Admin uchun to'liq dashboard statistikasi.
    """
    permission_classes = [IsAdmin]

    def get(self, request):
        from apps.users.models import User
        from apps.publications.models import Publication
        from apps.events.models import Event
        from apps.news.models import News

        now          = timezone.now()
        last_30_days = now - timedelta(days=30)
        last_7_days  = now - timedelta(days=7)

        # ── Users ──────────────────────────────────────────────
        users_total   = User.objects.filter(is_active=True).count()
        users_last_30 = User.objects.filter(created_at__gte=last_30_days).count()
        users_last_7  = User.objects.filter(created_at__gte=last_7_days).count()
        users_by_role = list(
            User.objects.values('role').annotate(count=Count('id')).order_by('role')
        )

        # ── Publications ───────────────────────────────────────
        pub_total     = Publication.objects.count()
        pub_published = Publication.objects.filter(status='published').count()
        pub_pending   = Publication.objects.filter(status='pending').count()
        pub_last_30   = Publication.objects.filter(created_at__gte=last_30_days).count()
        pub_by_type   = list(
            Publication.objects.filter(status='published')
            .values('resource_type').annotate(count=Count('id'))
            .order_by('-count')
        )
        top_downloads = list(
            Publication.objects.filter(status='published')
            .order_by('-downloads_count')
            .values('id', 'title', 'downloads_count')[:5]
        )
        total_downloads = Publication.objects.aggregate(
            total=Sum('downloads_count')
        )['total'] or 0

        # ── Events ─────────────────────────────────────────────
        events_upcoming = Event.objects.filter(
            is_published=True, event_date__gte=now
        ).count()
        events_past = Event.objects.filter(
            is_published=True, event_date__lt=now
        ).count()

        # ── News ───────────────────────────────────────────────
        news_published = News.objects.filter(status='published').count()
        news_draft     = News.objects.filter(status='draft').count()
        news_last_7    = News.objects.filter(
            status='published', published_at__gte=last_7_days
        ).count()

        return Response({
            'users': {
                'total':        users_total,
                'last_30_days': users_last_30,
                'last_7_days':  users_last_7,
                'by_role':      users_by_role,
            },
            'publications': {
                'total':           pub_total,
                'published':       pub_published,
                'pending_review':  pub_pending,
                'last_30_days':    pub_last_30,
                'by_type':         pub_by_type,
                'top_downloads':   top_downloads,
                'total_downloads': total_downloads,
            },
            'events': {
                'upcoming': events_upcoming,
                'past':     events_past,
            },
            'news': {
                'published':   news_published,
                'draft':       news_draft,
                'last_7_days': news_last_7,
            },
            'generated_at': now.isoformat(),
        })


class AdminUserGrowthView(APIView):
    """
    GET /api/v1/stats/admin/user-growth/?days=30
    Kunlik foydalanuvchilar o'sish grafigi uchun data.
    """
    permission_classes = [IsAdmin]

    def get(self, request):
        from apps.users.models import User

        days       = int(request.query_params.get('days', 30))
        now        = timezone.now()
        start_date = now - timedelta(days=days)

        # Bitta query — loop o'rniga
        growth = (
            User.objects
            .filter(created_at__gte=start_date)
            .annotate(date=TruncDate('created_at'))
            .values('date')
            .annotate(count=Count('id'))
            .order_by('date')
        )

        # Natijani dict ga — tez qidirish uchun
        growth_dict = {
            item['date'].strftime('%Y-%m-%d'): item['count']
            for item in growth
        }

        # Barcha kunlar uchun, bo'sh kunlar 0
        data = []
        for i in range(days, -1, -1):
            date = (now - timedelta(days=i)).strftime('%Y-%m-%d')
            data.append({'date': date, 'count': growth_dict.get(date, 0)})

        return Response({'days': days, 'data': data})


class AdminPublicationGrowthView(APIView):
    """
    GET /api/v1/stats/admin/publication-growth/?days=30
    Kunlik publikatsiyalar o'sish grafigi.
    """
    permission_classes = [IsAdmin]

    def get(self, request):
        from apps.publications.models import Publication

        days       = int(request.query_params.get('days', 30))
        now        = timezone.now()
        start_date = now - timedelta(days=days)

        # Bitta query — loop o'rniga
        growth = (
            Publication.objects
            .filter(status='published', published_at__gte=start_date)
            .annotate(date=TruncDate('published_at'))
            .values('date')
            .annotate(count=Count('id'))
            .order_by('date')
        )

        growth_dict = {
            item['date'].strftime('%Y-%m-%d'): item['count']
            for item in growth
        }

        data = []
        for i in range(days, -1, -1):
            date = (now - timedelta(days=i)).strftime('%Y-%m-%d')
            data.append({'date': date, 'count': growth_dict.get(date, 0)})

        return Response({'days': days, 'data': data})