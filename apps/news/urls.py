from django.urls import path
from .views import (
    NewsTagListView,
    NewsListView,
    NewsDetailView,
    AdminNewsListView,
    AdminNewsDetailView,
)

urlpatterns = [
    # Public
    path('',              NewsListView.as_view(),       name='news-list'),
    path('tags/',         NewsTagListView.as_view(),     name='news-tags'),
    path('<slug:slug>/',  NewsDetailView.as_view(),      name='news-detail'),

    # Admin
    path('admin/',            AdminNewsListView.as_view(),   name='admin-news'),
    path('admin/<uuid:pk>/',  AdminNewsDetailView.as_view(), name='admin-news-detail'),
]
