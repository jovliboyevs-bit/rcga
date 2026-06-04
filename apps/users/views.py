import uuid
from django.core.cache import cache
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
class PasswordResetRequestView(APIView):
    """
    POST /api/v1/auth/password-reset/
    {email} → email ga reset link yuboradi
    """
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email', '').strip()
        # Xavfsizlik: user bor-yo'qligini ochmaymiz
        try:
            user = User.objects.get(email=email, is_active=True)
            token = str(uuid.uuid4())
            # 1 soat amal qiladi
            cache.set(f'pwd_reset_{token}', user.pk, timeout=3600)
            # TODO: send_mail(user.email, token) — email sozlangach yoqiladi
        except User.DoesNotExist:
            pass
        return Response({'message': 'Agar email mavjud bo\'lsa, xat yuboriladi.'})


class PasswordResetConfirmView(APIView):
    """
    POST /api/v1/auth/password-reset-confirm/
    {token, new_password}
    """
    permission_classes = [AllowAny]

    def post(self, request):
        token = request.data.get('token', '')
        new_password = request.data.get('new_password', '')

        user_pk = cache.get(f'pwd_reset_{token}')
        if not user_pk:
            return Response(
                {'error': 'Token yaroqsiz yoki muddati o\'tgan.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = User.objects.get(pk=user_pk)
            user.set_password(new_password)
            user.save()
            cache.delete(f'pwd_reset_{token}')
            return Response({'message': 'Parol muvaffaqiyatli o\'zgartirildi.'})
        except User.DoesNotExist:
            return Response({'error': 'Foydalanuvchi topilmadi.'}, status=status.HTTP_400_BAD_REQUEST)