from django.urls import path
from .views import MyNotificationsView, MarkReadView

urlpatterns = [
    path('',                MyNotificationsView.as_view(), name='my-notifications'),
    path('read-all/',       MarkReadView.as_view(),        name='read-all-notifications'),
    path('<uuid:pk>/read/', MarkReadView.as_view(),        name='read-notification'),
]
