from rest_framework import serializers
from .models import News, NewsTag


class NewsTagSerializer(serializers.ModelSerializer):
    class Meta:
        model  = NewsTag
        fields = ['id', 'name', 'slug']


class NewsListSerializer(serializers.ModelSerializer):
    """Ro'yxat uchun — yengil versiya."""
    author_name = serializers.CharField(source='author.full_name', read_only=True)
    tags        = NewsTagSerializer(many=True, read_only=True)

    class Meta:
        model  = News
        fields = [
            'id', 'title', 'excerpt', 'news_type', 'cover_image',
            'author_name', 'tags', 'is_featured',
            'views_count', 'published_at', 'slug'
        ]


class NewsDetailSerializer(serializers.ModelSerializer):
    """To'liq maqola."""
    author_name   = serializers.CharField(source='author.full_name', read_only=True)
    author_avatar = serializers.ImageField(source='author.avatar', read_only=True)
    tags          = NewsTagSerializer(many=True, read_only=True)

    class Meta:
        model  = News
        fields = [
            'id', 'title', 'excerpt', 'body', 'news_type',
            'cover_image', 'author_name', 'author_avatar',
            'tags', 'is_featured', 'views_count',
            'published_at', 'created_at', 'slug'
        ]


class NewsCreateUpdateSerializer(serializers.ModelSerializer):
    """Admin yaratish/yangilash uchun."""
    tag_ids = serializers.ListField(
        child=serializers.UUIDField(),
        write_only=True,
        required=False
    )

    class Meta:
        model  = News
        fields = [
            'title', 'excerpt', 'body', 'news_type', 'status',
            'cover_image', 'is_featured', 'published_at', 'tag_ids'
        ]

    def validate_title(self, value):
        if not isinstance(value, dict) or 'en' not in value:
            raise serializers.ValidationError(
                "Title JSONB formatida: {'en': 'Title', 'ru': 'Название'}"
            )
        return value

    def create(self, validated_data):
        tag_ids = validated_data.pop('tag_ids', [])
        validated_data['author'] = self.context['request'].user

        # Status published bo'lsa published_at avtomatik
        if validated_data.get('status') == News.Status.PUBLISHED and not validated_data.get('published_at'):
            from django.utils import timezone
            validated_data['published_at'] = timezone.now()

        news = super().create(validated_data)
        if tag_ids:
            news.tags.set(NewsTag.objects.filter(id__in=tag_ids))
        return news

    def update(self, instance, validated_data):
        tag_ids = validated_data.pop('tag_ids', None)

        if validated_data.get('status') == News.Status.PUBLISHED and not instance.published_at:
            from django.utils import timezone
            validated_data['published_at'] = timezone.now()

        news = super().update(instance, validated_data)
        if tag_ids is not None:
            news.tags.set(NewsTag.objects.filter(id__in=tag_ids))
        return news
