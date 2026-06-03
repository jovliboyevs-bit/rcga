from django.urls import path
from .views import (
    CategoryListView,
    PublicationListView,
    PublicationDetailView,
    PublicationDownloadView,
    MyPublicationsView,
    MyPublicationUpdateView,
    AdminPublicationListView,
    AdminPublicationReviewView,
)

urlpatterns = [
    # Public
    path('',                        PublicationListView.as_view(),      name='publication-list'),
    path('<uuid:pk>/',              PublicationDetailView.as_view(),    name='publication-detail'),
    path('<uuid:pk>/download/',     PublicationDownloadView.as_view(),  name='publication-download'),
    path('categories/',             CategoryListView.as_view(),         name='category-list'),

    # Researcher
    path('my/',                     MyPublicationsView.as_view(),       name='my-publications'),
    path('my/<uuid:pk>/',           MyPublicationUpdateView.as_view(),  name='my-publication-detail'),

    # Admin
    path('admin/',                  AdminPublicationListView.as_view(),          name='admin-publications'),
    path('admin/<uuid:pk>/review/', AdminPublicationReviewView.as_view(),        name='admin-review'),
]
