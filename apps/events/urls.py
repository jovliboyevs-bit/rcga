from django.urls import path
from .views import (
    EventListView, EventDetailView, EventRegisterView,
    MyRegistrationsView, AdminEventView, AdminEventDetailView,
)

urlpatterns = [
    path('',                          EventListView.as_view(),        name='event-list'),
    path('<uuid:pk>/',                EventDetailView.as_view(),      name='event-detail'),
    path('<uuid:pk>/register/',       EventRegisterView.as_view(),    name='event-register'),
    path('my-registrations/',         MyRegistrationsView.as_view(),  name='my-registrations'),
    path('admin/',                    AdminEventView.as_view(),       name='admin-events'),
    path('admin/<uuid:pk>/',          AdminEventDetailView.as_view(), name='admin-event-detail'),
]
