from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # API v1
    path('api/v1/auth/', include('apps.users.urls')),
    path('api/v1/publications/', include('apps.publications.urls')),
    path('api/v1/events/', include('apps.events.urls')),
    path('api/v1/institutions/', include('apps.institutions.urls')),
    path('api/v1/news/', include('apps.news.urls')),
    path('api/v1/stats/', include('apps.statistics.urls')),
    path('api/v1/notifications/', include('apps.notifications.urls')),
    path('api/v1/search/', include('apps.search.urls')),

    # API Docs - /api/docs/ ga kirsang Swagger UI chiqadi
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
