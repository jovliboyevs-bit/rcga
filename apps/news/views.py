from rest_framework import generics, filters
from rest_framework.permissions import AllowAny
from django_filters.rest_framework import DjangoFilterBackend

from apps.users.permissions import IsAdmin
from .models import News, NewsTag
from .serializers import (
    NewsListSerializer,
    NewsDetailSerializer,
    NewsCreateUpdateSerializer,
    NewsTagSerializer,
)


# ─── Tags ─────────────────────────────────────────────────────────────────────

class NewsTagListView(generics.ListCreateAPIView):
    """
    GET  /api/v1/news/tags/   → barcha teglar
    POST /api/v1/news/tags/   → yangi teg (Admin)
    """
    queryset         = NewsTag.objects.all()
    serializer_class = NewsTagSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdmin()]
        return [AllowAny()]


# ─── Public ───────────────────────────────────────────────────────────────────

class NewsListView(generics.ListAPIView):
    """
    GET /api/v1/news/
    Faqat published yangiliklar.

    Query params:
      ?news_type=announcement  → tur bo'yicha
      ?is_featured=true        → featured yangiliklar
      ?search=climate          → qidirish
      ?ordering=-published_at  → tartib
    """
    serializer_class  = NewsListSerializer
    permission_classes = [AllowAny]
    filter_backends   = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields  = ['news_type', 'is_featured']
    search_fields     = ['title', 'excerpt']
    ordering_fields   = ['published_at', 'views_count']
    ordering          = ['-published_at']

    def get_queryset(self):
        return News.objects.filter(
            status=News.Status.PUBLISHED
        ).prefetch_related('tags').select_related('author')


class NewsDetailView(generics.RetrieveAPIView):
    """
    GET /api/v1/news/{slug}/
    Slug orqali yangilikni olish + views_count oshirish.
    """
    serializer_class   = NewsDetailSerializer
    permission_classes = [AllowAny]
    lookup_field       = 'slug'

    def get_queryset(self):
        return News.objects.filter(
            status=News.Status.PUBLISHED
        ).prefetch_related('tags').select_related('author')

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        News.objects.filter(pk=instance.pk).update(views_count=instance.views_count + 1)
        serializer = self.get_serializer(instance)
        return serializer.data if False else __import__('rest_framework.response', fromlist=['Response']).Response(serializer.data)


# ─── Admin ────────────────────────────────────────────────────────────────────

class AdminNewsListView(generics.ListCreateAPIView):
    """
    GET  /api/v1/news/admin/   → barcha statusdagi yangiliklar
    POST /api/v1/news/admin/   → yangi yaratish
    """
    permission_classes = [IsAdmin]
    filter_backends    = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields   = ['status', 'news_type', 'is_featured']
    search_fields      = ['title']

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return NewsCreateUpdateSerializer
        return NewsListSerializer

    def get_queryset(self):
        return News.objects.all().prefetch_related('tags').select_related('author')


class AdminNewsDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET/PATCH/DELETE /api/v1/news/admin/{id}/
    """
    permission_classes = [IsAdmin]
    queryset           = News.objects.all()

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return NewsCreateUpdateSerializer
        return NewsDetailSerializer
