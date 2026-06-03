from django.shortcuts import get_object_or_404
from rest_framework import generics, filters, status
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend

from apps.users.permissions import IsAdmin, IsResearcher, IsOwnerOrAdmin
from .models import Publication, Category, PublicationDownload
from .serializers import (
    PublicationListSerializer,
    PublicationDetailSerializer,
    PublicationCreateSerializer,
    PublicationUpdateSerializer,
    AdminPublicationReviewSerializer,
    CategorySerializer,
)


# ─── Category ────────────────────────────────────────────────────────────────

class CategoryListView(generics.ListCreateAPIView):
    """
    GET  /api/v1/publications/categories/   → barcha kategoriyalar
    POST /api/v1/publications/categories/   → yangi kategoriya (faqat Admin)
    """
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdmin()]
        return [AllowAny()]


# ─── Public Publications ──────────────────────────────────────────────────────

class PublicationListView(generics.ListAPIView):
    """
    GET /api/v1/publications/
    Faqat 'published' materiallar. Search, filter, pagination bor.

    Query params:
      ?search=climate          → title/description da qidirish
      ?category=<id>           → kategoriya bo'yicha
      ?resource_type=paper     → tur bo'yicha
      ?ordering=-downloads_count → tartib
    """
    serializer_class = PublicationListSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'resource_type', 'language']
    search_fields = ['title', 'description', 'tags']
    ordering_fields = ['created_at', 'downloads_count', 'views_count', 'published_at']
    ordering = ['-published_at']

    def get_queryset(self):
        return Publication.objects.filter(
            status=Publication.Status.PUBLISHED
        ).select_related('author', 'category')


class PublicationDetailView(generics.RetrieveAPIView):
    """
    GET /api/v1/publications/{id}/
    Ko'rilganlar sonini avtomatik oshiradi.
    """
    serializer_class = PublicationDetailSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Publication.objects.filter(
            status=Publication.Status.PUBLISHED
        ).select_related('author', 'category')

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        # Views counter
        Publication.objects.filter(pk=instance.pk).update(views_count=instance.views_count + 1)
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


class PublicationDownloadView(APIView):
    """
    GET /api/v1/publications/{id}/download/
    Faylni yuklab olish + statistika yozish.
    """
    permission_classes = [AllowAny]

    def get(self, request, pk):
        publication = get_object_or_404(
            Publication, pk=pk, status=Publication.Status.PUBLISHED
        )

        if not publication.file and not publication.external_url:
            return Response({'error': 'Fayl mavjud emas.'}, status=status.HTTP_404_NOT_FOUND)

        # Download statistikasi
        PublicationDownload.objects.create(
            publication=publication,
            user=request.user if request.user.is_authenticated else None,
            ip_address=request.META.get('REMOTE_ADDR')
        )
        Publication.objects.filter(pk=pk).update(downloads_count=publication.downloads_count + 1)

        if publication.external_url:
            return Response({'url': publication.external_url})

        file_url = request.build_absolute_uri(publication.file.url)
        return Response({'url': file_url, 'filename': publication.file.name.split('/')[-1]})


# ─── Researcher Views ─────────────────────────────────────────────────────────

class MyPublicationsView(generics.ListCreateAPIView):
    """
    GET  /api/v1/publications/my/   → o'zining materiallari (barcha statuslar)
    POST /api/v1/publications/my/   → yangi material yuklash
    """

    def get_permissions(self):
        return [IsResearcher()]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PublicationCreateSerializer
        return PublicationListSerializer

    def get_queryset(self):
        return Publication.objects.filter(
            author=self.request.user
        ).order_by('-created_at')


class MyPublicationUpdateView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/v1/publications/my/{id}/  → ko'rish
    PATCH  /api/v1/publications/my/{id}/  → yangilash (faqat draft/rejected holatda)
    DELETE /api/v1/publications/my/{id}/  → o'chirish
    """
    permission_classes = [IsResearcher, IsOwnerOrAdmin]
    serializer_class = PublicationUpdateSerializer

    def get_queryset(self):
        return Publication.objects.filter(author=self.request.user)

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.status == Publication.Status.PUBLISHED:
            return Response(
                {'error': 'Nashr qilingan materiallarni o\'zgartirib bo\'lmaydi. Adminga murojaat qiling.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().update(request, *args, **kwargs)


# ─── Admin Views ──────────────────────────────────────────────────────────────

class AdminPublicationListView(generics.ListAPIView):
    """
    GET /api/v1/publications/admin/
    Barcha statusdagi materiallar (faqat Admin).
    """
    serializer_class = PublicationListSerializer
    permission_classes = [IsAdmin]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['status', 'resource_type', 'category']
    search_fields = ['title']

    def get_queryset(self):
        return Publication.objects.all().select_related('author', 'category')


class AdminPublicationReviewView(generics.UpdateAPIView):
    """
    PATCH /api/v1/publications/admin/{id}/review/
    Admin materiallarni tasdiqlaydi yoki rad etadi.
    """
    serializer_class = AdminPublicationReviewSerializer
    permission_classes = [IsAdmin]
    queryset = Publication.objects.all()
    http_method_names = ['patch']
