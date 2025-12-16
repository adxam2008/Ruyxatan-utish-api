from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    RegisterAPIView,
    LoginAPIView,
    ProfileMeAPIView,
    ProfileUpdateAPIView
)

# Auth URLs
auth_urlpatterns = [
    path('register', RegisterAPIView.as_view(), name='auth-register'),
    path('login', LoginAPIView.as_view(), name='auth-login'),
    path('token/refresh', TokenRefreshView.as_view(), name='token-refresh'),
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