from django.db.models import Q
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.publications.models import Publication
from apps.publications.serializers import PublicationListSerializer
from apps.events.models import Event
from apps.events.serializers import EventListSerializer
from apps.news.models import News
from apps.news.serializers import NewsListSerializer
from apps.institutions.models import Institution
from apps.institutions.serializers import InstitutionListSerializer


class GlobalSearchView(APIView):
    """
    GET /api/v1/search/?q=climate&type=all
    Barcha modellar bo'yicha qidirish.

    Query params:
      q    — qidiruv so'zi (majburiy, min 2 harf)
      type — publications | events | news | institutions | all (default: all)
      lang — en | ru | uz (default: en)
    """
    permission_classes = [AllowAny]

    def get(self, request):
        query = request.query_params.get('q', '').strip()
        search_type = request.query_params.get('type', 'all')
        lang = request.query_params.get('lang', 'en')

        if len(query) < 2:
            return Response({
                'error': "Qidiruv so'zi kamida 2 ta harf bo'lishi kerak.",
                'results': {}
            })

        results = {}
        total   = 0

        # ── Publications ──────────────────────────────────────
        if search_type in ('all', 'publications'):
            pubs = Publication.objects.filter(
                status='published'
            ).filter(
                Q(title__icontains=query) |
                Q(description__icontains=query)
            ).select_related('author', 'category')[:10]

            results['publications'] = {
                'count': pubs.count(),
                'items': PublicationListSerializer(pubs, many=True, context={'request': request}).data
            }
            total += pubs.count()

        # ── Events ────────────────────────────────────────────
        if search_type in ('all', 'events'):
            events = Event.objects.filter(
                is_published=True
            ).filter(
                Q(title__icontains=query) |
                Q(description__icontains=query)
            )[:10]

            results['events'] = {
                'count': events.count(),
                'items': EventListSerializer(events, many=True).data
            }
            total += events.count()

        # ── News ──────────────────────────────────────────────
        if search_type in ('all', 'news'):
            news = News.objects.filter(
                status='published'
            ).filter(
                Q(title__icontains=query) |
                Q(excerpt__icontains=query) |
                Q(body__icontains=query)
            ).select_related('author')[:10]

            results['news'] = {
                'count': news.count(),
                'items': NewsListSerializer(news, many=True).data
            }
            total += news.count()

        # ── Institutions ──────────────────────────────────────
        if search_type in ('all', 'institutions'):
            institutions = Institution.objects.filter(
                is_active=True
            ).filter(
                Q(name__icontains=query) |
                Q(short_name__icontains=query) |
                Q(city__icontains=query)
            ).select_related('country')[:10]

            results['institutions'] = {
                'count': institutions.count(),
                'items': InstitutionListSerializer(institutions, many=True).data
            }
            total += institutions.count()

        return Response({
            'query':        query,
            'total_results': total,
            'results':      results,
        })
