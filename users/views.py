from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import UserProfile
from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    UserSerializer,
    ProfileUpdateSerializer
)

User = get_user_model()


class RegisterAPIView(generics.CreateAPIView):
    """
    API endpoint for user registration
    POST /api/auth/register
    """
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer
    
    @swagger_auto_schema(
        operation_description="Yangi foydalanuvchini ro'yxatdan o'tkazish. Telefon raqami unique bo'lishi kerak.",
        operation_summary="Ro'yxatdan o'tish",
        tags=['Authentication'],
        responses={
            201: openapi.Response(
                description="Ro'yxatdan o'tish muvaffaqiyatli",
                examples={
                    "application/json": {
                        "message": "Ro'yxatdan o'tish muvaffaqiyatli!",
                        "user": {
                            "id": 1,
                            "phone": "+998901234567",
                            "email": "user@example.com",
                            "status": "pending_bot"
                        },
                        "tokens": {
                            "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
                            "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
                        }
                    }
                }
            ),
            400: "Validatsiya xatosi"
        }
    )
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'message': "Ro'yxatdan o'tish muvaffaqiyatli!",
            'user': {
                'id': user.id,
                'phone': user.phone,
                'email': user.email,
                'status': user.status
            },
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_201_CREATED)


class LoginAPIView(APIView):
    """
    API endpoint for user login
    POST /api/auth/login
    """
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer
    
    @swagger_auto_schema(
        operation_description="Telefon raqami va parol orqali tizimga kirish",
        operation_summary="Tizimga kirish",
        tags=['Authentication'],
        request_body=LoginSerializer,
        responses={
            200: openapi.Response(
                description="Tizimga kirish muvaffaqiyatli",
                examples={
                    "application/json": {
                        "message": "Tizimga kirish muvaffaqiyatli!",
                        "user": {
                            "id": 1,
                            "phone": "+998901234567",
                            "email": "user@example.com",
                            "status": "active"
                        },
                        "tokens": {
                            "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
                            "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
                        }
                    }
                }
            ),
            400: "Telefon raqami yoki parol noto'g'ri"
        }
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = serializer.validated_data['user']
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'message': "Tizimga kirish muvaffaqiyatli!",
            'user': {
                'id': user.id,
                'phone': user.phone,
                'email': user.email,
                'status': user.status
            },
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_200_OK)


class ProfileMeAPIView(generics.RetrieveAPIView):
    """
    API endpoint to get current user's profile
    GET /api/profile/me
    """
    permission_classes = [IsAuthenticated]
    serializer_class = UserSerializer
    
    @swagger_auto_schema(
        operation_description="Joriy foydalanuvchining profil ma'lumotlarini olish",
        operation_summary="Profil ma'lumotlari",
        tags=['Profile'],
        responses={
            200: UserSerializer,
            401: "Autentifikatsiya talab qilinadi"
        },
        security=[{'Bearer': []}]
    )
    def get_object(self):
        return self.request.user


class ProfileUpdateAPIView(generics.UpdateAPIView):
    """
    API endpoint to update current user's profile
    PUT /api/profile/update
    PATCH /api/profile/update
    """
    permission_classes = [IsAuthenticated]
    serializer_class = ProfileUpdateSerializer
    
    @swagger_auto_schema(
        operation_description="Joriy foydalanuvchining profil ma'lumotlarini yangilash",
        operation_summary="Profilni yangilash",
        tags=['Profile'],
        responses={
            200: openapi.Response(
                description="Profil muvaffaqiyatli yangilandi",
                examples={
                    "application/json": {
                        "message": "Profil muvaffaqiyatli yangilandi!",
                        "user": {
                            "id": 1,
                            "phone": "+998901234567",
                            "email": "user@example.com",
                            "status": "active",
                            "profile": {
                                "first_name": "John",
                                "last_name": "Doe",
                                "bio": "Backend Developer",
                                "avatar": "/media/avatars/photo.jpg"
                            }
                        }
                    }
                }
            ),
            401: "Autentifikatsiya talab qilinadi"
        },
        security=[{'Bearer': []}]
    )
    def get_object(self):
        return self.request.user
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        # Return updated user data
        user_serializer = UserSerializer(instance)
        
        return Response({
            'message': "Profil muvaffaqiyatli yangilandi!",
            'user': user_serializer.data
        }, status=status.HTTP_200_OK)
    
    def partial_update(self, request, *args, **kwargs):
        kwargs['partial'] = True
        return self.update(request, *args, **kwargs)