from django.contrib import admin
from .models import CompanyProfile, Project, FundingOpportunity

@admin.register(CompanyProfile)
class CompanyProfileAdmin(admin.ModelAdmin):
    list_display = ('section', 'title', 'updated_at')
    list_filter = ('section',)
    search_fields = ('title', 'content')

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'budget', 'start_date', 'end_date')
    list_filter = ('status',)
    search_fields = ('title', 'description')

@admin.register(FundingOpportunity)
class FundingOpportunityAdmin(admin.ModelAdmin):
    list_display = ('title', 'amount', 'deadline')
    search_fields = ('title', 'description')