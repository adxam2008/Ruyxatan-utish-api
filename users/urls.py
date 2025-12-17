from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    RegisterAPIView,
    LoginAPIView,
    ProfileMeAPIView,
    ProfileUpdateAPIView,
    ChangePasswordAPIView,
    PasswordResetRequestAPIView,
    PasswordResetConfirmAPIView,
    LogoutAPIView,
)

# Auth URLs
auth_urlpatterns = [
    path('register', RegisterAPIView.as_view(), name='auth-register'),
    path('login', LoginAPIView.as_view(), name='auth-login'),
    path('logout', LogoutAPIView.as_view(), name='auth-logout'),
    path('token/refresh', TokenRefreshView.as_view(), name='token-refresh'),
    path('change-password', ChangePasswordAPIView.as_view(), name='change-password'),
    path('password/reset', PasswordResetRequestAPIView.as_view(), name='password-reset'),
    path('password/reset/confirm', PasswordResetConfirmAPIView.as_view(), name='password-reset-confirm'),
]

# Profile URLs
profile_urlpatterns = [
    path('me', ProfileMeAPIView.as_view(), name='profile-me'),
    path('update', ProfileUpdateAPIView.as_view(), name='profile-update'),
]

# Main URL patterns
urlpatterns = [
    path('api/auth/', include(auth_urlpatterns)),
    path('api/profile/', include(profile_urlpatterns)),
]