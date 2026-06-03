from rest_framework import serializers
from .models import Publication, Category, PublicationDownload
from apps.users.serializers import UserProfileSerializer


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model  = Category
        fields = ['id', 'name', 'slug']


class PublicationListSerializer(serializers.ModelSerializer):
    """Ro'yxat uchun - yengil versiya (barcha maydonlar shart emas)."""
    author_name = serializers.CharField(source='author.full_name', read_only=True)
    category_name = serializers.JSONField(source='category.name', read_only=True)

    class Meta:
        model  = Publication
        fields = [
            'id', 'title', 'description', 'resource_type', 'category_name',
            'author_name', 'thumbnail', 'status', 'downloads_count',
            'views_count', 'created_at', 'published_at'
        ]


class PublicationDetailSerializer(serializers.ModelSerializer):
    """To'liq ma'lumot - bitta publication uchun."""
    author   = UserProfileSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    file_url = serializers.SerializerMethodField()

    class Meta:
        model  = Publication
        fields = [
            'id', 'title', 'description', 'resource_type', 'category',
            'tags', 'language', 'file_url', 'thumbnail', 'external_url',
            'author', 'status', 'downloads_count', 'views_count',
            'created_at', 'published_at'
        ]

    def get_file_url(self, obj):
        """Faylga xavfsiz URL qaytaradi."""
        if obj.file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.file.url)
            return obj.file.url
        return obj.external_url or None


class PublicationCreateSerializer(serializers.ModelSerializer):
    """Researcher yangi material yuklash uchun."""

    class Meta:
        model  = Publication
        fields = [
            'title', 'description', 'resource_type', 'category',
            'tags', 'language', 'file', 'thumbnail', 'external_url'
        ]

    def validate_title(self, value):
        if not isinstance(value, dict) or 'en' not in value:
            raise serializers.ValidationError(
                "Title JSONB formatida bo'lishi va 'en' kaliti bo'lishi shart. "
                "Misol: {'en': 'Title', 'ru': 'Название'}"
            )
        return value

    def create(self, validated_data):
        # Author avtomatik — so'rov yuborgan foydalanuvchi
        validated_data['author'] = self.context['request'].user
        validated_data['status'] = Publication.Status.PENDING
        return super().create(validated_data)


class PublicationUpdateSerializer(serializers.ModelSerializer):
    """Author o'z materialini yangilash uchun."""

    class Meta:
        model  = Publication
        fields = ['title', 'description', 'tags', 'language', 'file', 'thumbnail', 'external_url']


class AdminPublicationReviewSerializer(serializers.ModelSerializer):
    """Admin tasdiqlash yoki rad etish uchun."""

    class Meta:
        model  = Publication
        fields = ['status', 'rejection_reason']

    def validate(self, attrs):
        if attrs.get('status') == Publication.Status.REJECTED and not attrs.get('rejection_reason'):
            raise serializers.ValidationError(
                {"rejection_reason": "Rad etish sababini ko'rsating!"}
            )
        return attrs

    def update(self, instance, validated_data):
        if validated_data.get('status') == Publication.Status.PUBLISHED:
            from django.utils import timezone
            validated_data['published_at'] = timezone.now()
        return super().update(instance, validated_data)
