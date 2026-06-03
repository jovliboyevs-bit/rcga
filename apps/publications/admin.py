from django.contrib import admin
from .models import Publication, Category, PublicationDownload


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['slug', 'name']
    prepopulated_fields = {'slug': []}


@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):
    list_display  = ['__str__', 'resource_type', 'author', 'status', 'downloads_count', 'created_at']
    list_filter   = ['status', 'resource_type', 'language']
    search_fields = ['title']
    readonly_fields = ['downloads_count', 'views_count', 'created_at', 'updated_at']

    actions = ['approve_publications']

    def approve_publications(self, request, queryset):
        from django.utils import timezone
        queryset.filter(status='pending').update(status='published', published_at=timezone.now())
    approve_publications.short_description = "Tanlangan materiallarni tasdiqlash"
