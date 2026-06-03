from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display  = ['email', 'full_name', 'organization', 'role', 'is_active', 'created_at']
    list_filter   = ['role', 'is_active', 'country']
    search_fields = ['email', 'first_name', 'last_name', 'organization']
    ordering      = ['-created_at']

    fieldsets = (
        (None,           {'fields': ('email', 'password')}),
        ('Shaxsiy',      {'fields': ('first_name', 'last_name', 'bio', 'avatar')}),
        ('Tashkilot',    {'fields': ('organization', 'country')}),
        ('Huquqlar',     {'fields': ('role', 'is_active', 'is_staff', 'is_superuser')}),
        ('Sanalar',      {'fields': ('last_login', 'created_at')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'password1', 'password2', 'role'),
        }),
    )
    readonly_fields = ['created_at', 'last_login']
