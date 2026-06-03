from django.urls import path
from .views import (
    CountryListView,
    InstitutionListView,
    InstitutionDetailView,
    InstitutionMembersView,
    AdminInstitutionListView,
    AdminInstitutionDetailView,
    AdminAddMemberView,
)

urlpatterns = [
    # Public
    path('',                                    InstitutionListView.as_view(),       name='institution-list'),
    path('<uuid:pk>/',                          InstitutionDetailView.as_view(),     name='institution-detail'),
    path('<uuid:pk>/members/',                  InstitutionMembersView.as_view(),    name='institution-members'),
    path('countries/',                          CountryListView.as_view(),           name='country-list'),

    # Admin
    path('admin/',                              AdminInstitutionListView.as_view(),  name='admin-institutions'),
    path('admin/<uuid:pk>/',                    AdminInstitutionDetailView.as_view(),name='admin-institution-detail'),
    path('admin/<uuid:pk>/members/',            AdminAddMemberView.as_view(),        name='admin-add-member'),
    path('admin/<uuid:pk>/members/<uuid:user_id>/', AdminAddMemberView.as_view(),   name='admin-remove-member'),
]
