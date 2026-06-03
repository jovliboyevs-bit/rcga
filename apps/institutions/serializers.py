from rest_framework import serializers
from .models import Country, Institution, InstitutionMember


class CountrySerializer(serializers.ModelSerializer):
    institutions_count = serializers.SerializerMethodField()

    class Meta:
        model  = Country
        fields = ['id', 'name', 'code', 'flag', 'institutions_count']

    def get_institutions_count(self, obj):
        return obj.institutions.filter(is_active=True).count()


class InstitutionListSerializer(serializers.ModelSerializer):
    """Ro'yxat uchun — yengil versiya."""
    country_name = serializers.JSONField(source='country.name', read_only=True)
    country_code = serializers.CharField(source='country.code', read_only=True)
    members_count = serializers.IntegerField(read_only=True)

    class Meta:
        model  = Institution
        fields = [
            'id', 'name', 'short_name', 'institution_type',
            'country_name', 'country_code', 'city',
            'logo', 'website', 'is_featured', 'members_count'
        ]


class InstitutionDetailSerializer(serializers.ModelSerializer):
    """To'liq ma'lumot."""
    country = CountrySerializer(read_only=True)
    members_count = serializers.IntegerField(read_only=True)

    class Meta:
        model  = Institution
        fields = [
            'id', 'name', 'short_name', 'description',
            'institution_type', 'country', 'city',
            'website', 'email', 'phone', 'address',
            'logo', 'cover_image', 'is_featured',
            'members_count', 'created_at'
        ]


class InstitutionCreateUpdateSerializer(serializers.ModelSerializer):
    """Admin yaratish/yangilash uchun."""

    class Meta:
        model  = Institution
        fields = [
            'name', 'short_name', 'description', 'institution_type',
            'country', 'city', 'website', 'email', 'phone', 'address',
            'logo', 'cover_image', 'is_active', 'is_featured'
        ]

    def validate_name(self, value):
        if not isinstance(value, dict) or 'en' not in value:
            raise serializers.ValidationError(
                "Name JSONB formatida: {'en': 'Name', 'ru': 'Название'}"
            )
        return value


class InstitutionMemberSerializer(serializers.ModelSerializer):
    """Institution a'zolari."""
    user_name  = serializers.CharField(source='user.full_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    user_avatar = serializers.ImageField(source='user.avatar', read_only=True)

    class Meta:
        model  = InstitutionMember
        fields = ['id', 'user', 'user_name', 'user_email', 'user_avatar', 'position', 'is_active']


class AddMemberSerializer(serializers.ModelSerializer):
    """Admin institutga user qo'shish uchun."""

    class Meta:
        model  = InstitutionMember
        fields = ['user', 'position']

    def validate(self, attrs):
        institution = self.context['institution']
        if InstitutionMember.objects.filter(
            institution=institution,
            user=attrs['user']
        ).exists():
            raise serializers.ValidationError("Bu foydalanuvchi allaqachon a'zo!")
        return attrs

    def create(self, validated_data):
        validated_data['institution'] = self.context['institution']
        return super().create(validated_data)
