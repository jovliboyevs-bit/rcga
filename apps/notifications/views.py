from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Notification
from .serializers import NotificationSerializer


class MyNotificationsView(generics.ListAPIView):
    """
    GET /api/v1/notifications/
    Foydalanuvchining barcha bildirishnomalari.
    ?is_read=false → faqat o'qilmaganlar
    """
    serializer_class   = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Notification.objects.filter(user=self.request.user)
        is_read = self.request.query_params.get('is_read')
        if is_read == 'false':
            qs = qs.filter(is_read=False)
        return qs

    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        # Unread count ham qo'shib qaytaramiz
        unread = Notification.objects.filter(user=request.user, is_read=False).count()
        response.data['unread_count'] = unread
        return response


class MarkReadView(APIView):
    """
    POST /api/v1/notifications/{id}/read/   → bitta o'qildi
    POST /api/v1/notifications/read-all/    → hammasi o'qildi
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, pk=None):
        if pk:
            notif = Notification.objects.filter(pk=pk, user=request.user).first()
            if not notif:
                return Response({'error': 'Topilmadi.'}, status=status.HTTP_404_NOT_FOUND)
            notif.mark_as_read()
            return Response({'message': 'O\'qildi.'})

        # read-all
        from django.utils import timezone
        Notification.objects.filter(user=request.user, is_read=False).update(
            is_read=True, read_at=timezone.now()
        )
        return Response({'message': 'Barcha bildirishnomalar o\'qildi.'})
