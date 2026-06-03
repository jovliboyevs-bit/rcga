from django.contrib.auth import get_user_model
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken

from .permissions import IsAdmin
from .serializers import (
    RegisterSerializer,
    UserProfileSerializer,
    UserUpdateSerializer,
    ChangePasswordSerializer,
    AdminUserListSerializer,
    AdminRoleUpdateSerializer,
    CustomTokenObtainPairSerializer,
)

User = get_user_model()


# ─── Auth Views ──────────────────────────────────────────────────────────────

class LoginView(TokenObtainPairView):
    """
    POST /api/v1/auth/login/
    {email, password} → {access, refresh, user}
    """
    serializer_class = CustomTokenObtainPairSerializer


class RegisterView(generics.CreateAPIView):
    """
    POST /api/v1/auth/register/
    Yangi foydalanuvchi yaratish. Default rol: 'user'
    """
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Register bo'lgan zahoti JWT token beramiz — alohida login shart emas
        refresh = RefreshToken.for_user(user)
        return Response({
            'message': "Ro'yxatdan muvaffaqiyatli o'tdingiz!",
            'user': UserProfileSerializer(user).data,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }, status=status.HTTP_201_CREATED)


class LogoutView(APIView):
    """
    POST /api/v1/auth/logout/
    Refresh tokenni blacklistga qo'shadi (o'chiriladi).
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({'message': 'Tizimdan muvaffaqiyatli chiqdingiz.'})
        except Exception:
            return Response({'error': 'Noto\'g\'ri token.'}, status=status.HTTP_400_BAD_REQUEST)


# ─── Profile Views ───────────────────────────────────────────────────────────

class MyProfileView(generics.RetrieveUpdateAPIView):
    """
    GET  /api/v1/auth/me/   → profilni ko'rish
    PUT  /api/v1/auth/me/   → profilni yangilash
    PATCH /api/v1/auth/me/  → qisman yangilash
    """
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return UserUpdateSerializer
        return UserProfileSerializer

    def get_object(self):
        return self.request.user


class ChangePasswordView(APIView):
    """
    POST /api/v1/auth/change-password/
    {old_password, new_password}
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        # Parol o'zgargach barcha tokenlar invalidatsiya qilinadi
        # Foydalanuvchi qayta login qilishi kerak
        return Response({'message': 'Parol muvaffaqiyatli o\'zgartirildi. Qayta kiring.'})


# ─── Admin Views ─────────────────────────────────────────────────────────────

class AdminUserListView(generics.ListAPIView):
    """
    GET /api/v1/auth/admin/users/
    Barcha foydalanuvchilar ro'yxati (faqat Admin).
    """
    serializer_class = AdminUserListSerializer
    permission_classes = [IsAdmin]
    queryset = User.objects.all().order_by('-created_at')


class AdminUserDetailView(generics.RetrieveUpdateAPIView):
    """
    GET   /api/v1/auth/admin/users/{id}/   → user ma'lumotlari
    PATCH /api/v1/auth/admin/users/{id}/   → rol yoki is_active o'zgartirish
    """
    permission_classes = [IsAdmin]
    queryset = User.objects.all()

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return AdminRoleUpdateSerializer
        return AdminUserListSerializer
