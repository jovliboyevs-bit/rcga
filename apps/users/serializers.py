from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    JWT token ichiga qo'shimcha user ma'lumotlari qo'shiladi.
    Frontend decode qilib, rolni biladi — alohida /me request yubormasdan.
    """

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['email']     = user.email
        token['full_name'] = user.full_name
        token['role']      = user.role
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        # Response ga user ma'lumotlari qo'shiladi
        data['user'] = UserProfileSerializer(self.user).data
        return data


class RegisterSerializer(serializers.ModelSerializer):
    """Yangi foydalanuvchi ro'yxatdan o'tishi uchun."""
    password  = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, label="Parolni tasdiqlang")

    class Meta:
        model  = User
        fields = [
            'email', 'first_name', 'last_name',
            'organization', 'country', 'password', 'password2'
        ]

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Parollar mos kelmadi!"})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """Foydalanuvchi profilini ko'rish uchun (read-only)."""
    full_name = serializers.CharField(read_only=True)

    class Meta:
        model  = User
        fields = [
            'id', 'email', 'first_name', 'last_name', 'full_name',
            'organization', 'country', 'bio', 'avatar', 'role', 'created_at'
        ]
        read_only_fields = ['id', 'email', 'role', 'created_at']


class UserUpdateSerializer(serializers.ModelSerializer):
    """Foydalanuvchi o'z profilini yangilashi uchun."""

    class Meta:
        model  = User
        fields = ['first_name', 'last_name', 'organization', 'country', 'bio', 'avatar']


class ChangePasswordSerializer(serializers.Serializer):
    """Parol almashtirish."""
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, validators=[validate_password])

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Eski parol noto'g'ri!")
        return value

    def save(self):
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user


class AdminUserListSerializer(serializers.ModelSerializer):
    """Admin paneli uchun - barcha userlarni ko'rish."""
    full_name = serializers.CharField(read_only=True)

    class Meta:
        model  = User
        fields = ['id', 'email', 'full_name', 'organization', 'country', 'role', 'is_active', 'created_at']


class AdminRoleUpdateSerializer(serializers.ModelSerializer):
    """Admin foydalanuvchi rolini o'zgartirishi uchun."""

    class Meta:
        model  = User
        fields = ['role', 'is_active']
