from django.contrib import admin
from .models import News, NewsTag


@admin.register(NewsTag)
class NewsTagAdmin(admin.ModelAdmin):
    list_display = ['slug', 'name']
    prepopulated_fields = {'slug': []}


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display  = ['__str__', 'news_type', 'author', 'status', 'is_featured', 'views_count', 'published_at']
    list_filter   = ['status', 'news_type', 'is_featured']
    search_fields = ['title']
    list_editable = ['status', 'is_featured']
    readonly_fields = ['views_count', 'created_at', 'updated_at']

    actions = ['publish_news']

    def publish_news(self, request, queryset):
        from django.utils import timezone
        queryset.filter(status='draft').update(status='published', published_at=timezone.now())
    publish_news.short_description = "Tanlangan yangiliklarni nashr qilish"
