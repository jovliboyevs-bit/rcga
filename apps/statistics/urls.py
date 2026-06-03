from django.urls import path
from .views import (
    PublicStatsView,
    AdminDashboardView,
    AdminUserGrowthView,
    AdminPublicationGrowthView,
)

urlpatterns = [
    # Public
    path('public/',                    PublicStatsView.as_view(),             name='public-stats'),

    # Admin
    path('admin/dashboard/',           AdminDashboardView.as_view(),          name='admin-dashboard'),
    path('admin/user-growth/',         AdminUserGrowthView.as_view(),         name='admin-user-growth'),
    path('admin/publication-growth/',  AdminPublicationGrowthView.as_view(),  name='admin-pub-growth'),
]
