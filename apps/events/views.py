from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils import timezone

from apps.users.models import HasGranularPermission  # Biz yaratgan yangi RBAC xizmati
from .models import Event, EventRegistration
from .serializers import (
    EventListSerializer, EventDetailSerializer,
    EventCreateUpdateSerializer, EventRegistrationSerializer,
)


class EventListView(generics.ListAPIView):
    """
    GET /api/v1/events/ — nashr qilingan tadbirlar.
    Taqvim filterlari model maydonlariga moslab to'g'rilandi: ?filter_type=upcoming, past, monthly
    """
    serializer_class = EventListSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        # 🌟 SWAGGER HIMOYA: Schema generatsiya bo'layotganda bo'sh queryset qaytaradi
        if getattr(self, 'swagger_fake_view', False):
            return Event.objects.none()

        queryset = Event.objects.filter(is_published=True)
        filter_type = self.request.query_params.get('filter_type', None)
        now = timezone.now()

        # ✅ TO'G'RILANDI: start_date o'rniga modeldagi real maydon 'event_date' ishlatildi
        if filter_type == 'upcoming':
            return queryset.filter(event_date__gte=now).order_by('event_date')
        elif filter_type == 'past':
            return queryset.filter(event_date__lt=now).order_by('-event_date')
        elif filter_type == 'monthly':
            year = self.request.query_params.get('year', now.year)
            month = self.request.query_params.get('month', now.month)
            return queryset.filter(event_date__year=year, event_date__month=month).order_by('event_date')

        return queryset.order_by('-event_date')


class EventDetailView(generics.RetrieveAPIView):
    """GET /api/v1/events/{id}/"""
    serializer_class = EventDetailSerializer
    permission_classes = [AllowAny]
    queryset = Event.objects.filter(is_published=True)


class EventRegisterView(APIView):
    """
    POST   /api/v1/events/{id}/register/   → tadbirga yozilish
    DELETE /api/v1/events/{id}/register/   → yozilishni bekor qilish
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        event = Event.objects.filter(pk=pk, is_published=True).first()
        if not event:
            return Response({'error': 'Tadbir topilmadi.'}, status=status.HTTP_404_NOT_FOUND)
        if event.is_full:
            return Response({'error': 'Tadbir to\'la.'}, status=status.HTTP_400_BAD_REQUEST)

        reg, created = EventRegistration.objects.get_or_create(
            event=event, user=request.user,
            defaults={'note': request.data.get('note', '')}
        )
        if not created:
            return Response({'error': 'Siz allaqachon yozilgansiz.'}, status=status.HTTP_400_BAD_REQUEST)

        return Response(EventRegistrationSerializer(reg).data, status=status.HTTP_201_CREATED)

    def delete(self, request, pk):
        EventRegistration.objects.filter(event_id=pk, user=request.user).delete()
        return Response({'message': 'Yozilish bekor qilindi.'})


class MyRegistrationsView(generics.ListAPIView):
    """GET /api/v1/events/my-registrations/ — foydalanuvchi yozilgan tadbirlari."""
    serializer_class = EventRegistrationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # 🌟 SWAGGER HIMOYA: Tizimga kirmagan (Anonymous) Swagger foydalanuvchisi uchun UUID xatosini oldini oladi
        if getattr(self, 'swagger_fake_view', False) or not self.request.user.is_authenticated:
            return EventRegistration.objects.none()

        return EventRegistration.objects.filter(user=self.request.user).select_related('event')
# =====================================================================
# ADMIN & MANAGEMENT (ENTERPRISE GRANULAR RBAC SYSTEM JORIY ETILDI)
# =====================================================================

class AdminEventView(generics.ListCreateAPIView):
    """GET/POST /api/v1/events/admin/"""
    permission_classes = [HasGranularPermission]
    required_permission = 'can_manage_events'

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return EventCreateUpdateSerializer
        return EventListSerializer

    def get_queryset(self):
        # 🌟 SWAGGER HIMOYA
        if getattr(self, 'swagger_fake_view', False):
            return Event.objects.none()

        return Event.objects.all().order_by('-created_at')


class AdminEventDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET/PATCH/DELETE /api/v1/events/admin/{id}/"""
    permission_classes = [HasGranularPermission]
    required_permission = 'can_manage_events'
    serializer_class = EventCreateUpdateSerializer
    queryset = Event.objects.all()