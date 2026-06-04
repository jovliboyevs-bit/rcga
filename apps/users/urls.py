from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import PasswordResetRequestView, PasswordResetConfirmView
from .views import (
    LoginView,
    RegisterView,
    LogoutView,
    MyProfileView,
    ChangePasswordView,
    AdminUserListView,
    AdminUserDetailView,
)

urlpatterns = [
    # Auth
    path('login/',           LoginView.as_view(),         name='login'),
    path('register/',        RegisterView.as_view(),       name='register'),
    path('logout/',          LogoutView.as_view(),         name='logout'),
    path('token/refresh/',   TokenRefreshView.as_view(),   name='token-refresh'),

    # Profile
    path('me/',              MyProfileView.as_view(),      name='my-profile'),
    path('change-password/', ChangePasswordView.as_view(), name='change-password'),

    # Admin
    path('admin/users/',         AdminUserListView.as_view(),             name='admin-users'),
    path('admin/users/<uuid:pk>/', AdminUserDetailView.as_view(),         name='admin-user-detail'),
    path('password-reset/',         PasswordResetRequestView.as_view(),  name='password-reset'),
    path('password-reset-confirm/', PasswordResetConfirmView.as_view(),  name='password-reset-confirm'),
]
