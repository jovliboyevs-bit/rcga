from django.contrib import admin
from .models import Country, Institution, InstitutionMember


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display  = ['code', 'name']
    search_fields = ['code', 'name']


@admin.register(Institution)
class InstitutionAdmin(admin.ModelAdmin):
    list_display  = ['short_name', 'institution_type', 'country', 'is_active', 'is_featured', 'members_count']
    list_filter   = ['institution_type', 'country', 'is_active', 'is_featured']
    search_fields = ['short_name', 'name']
    list_editable = ['is_active', 'is_featured']


@admin.register(InstitutionMember)
class InstitutionMemberAdmin(admin.ModelAdmin):
    list_display  = ['user', 'institution', 'position', 'is_active']
    list_filter   = ['institution', 'is_active']
    search_fields = ['user__email', 'user__first_name']
