from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.users.permissions import IsAdmin
from .models import Event, EventRegistration
from .serializers import (
    EventListSerializer, EventDetailSerializer,
    EventCreateUpdateSerializer, EventRegistrationSerializer,
)


class EventListView(generics.ListAPIView):
    """GET /api/v1/events/ — nashr qilingan tadbirlar."""
    serializer_class  = EventListSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Event.objects.filter(is_published=True)


class EventDetailView(generics.RetrieveAPIView):
    """GET /api/v1/events/{id}/"""
    serializer_class  = EventDetailSerializer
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
    serializer_class  = EventRegistrationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return EventRegistration.objects.filter(user=self.request.user).select_related('event')


# Admin
class AdminEventView(generics.ListCreateAPIView):
    """GET/POST /api/v1/events/admin/"""
    permission_classes = [IsAdmin]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return EventCreateUpdateSerializer
        return EventListSerializer

    def get_queryset(self):
        return Event.objects.all()


class AdminEventDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET/PATCH/DELETE /api/v1/events/admin/{id}/"""
    permission_classes = [IsAdmin]
    serializer_class   = EventCreateUpdateSerializer
    queryset = Event.objects.all()
