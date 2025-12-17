from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from django.core.cache import cache
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import random

from .models import UserProfile
from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    UserSerializer,
    ProfileUpdateSerializer,
    ChangePasswordSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
    LogoutSerializer,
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


# ==================== YANGI API VIEWS ====================

class ChangePasswordAPIView(APIView):
    """
    API endpoint to change password
    POST /api/auth/change-password
    """
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(
        operation_description="Parolni o'zgartirish",
        operation_summary="Parolni o'zgartirish",
        tags=['Authentication'],
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['old_password', 'new_password', 'new_password_confirm'],
            properties={
                'old_password': openapi.Schema(type=openapi.TYPE_STRING, description='Eski parol'),
                'new_password': openapi.Schema(type=openapi.TYPE_STRING, description='Yangi parol'),
                'new_password_confirm': openapi.Schema(type=openapi.TYPE_STRING, description='Yangi parol (takror)'),
            }
        ),
        responses={
            200: openapi.Response(
                description="Parol muvaffaqiyatli o'zgartirildi",
                examples={
                    "application/json": {
                        "message": "Parol muvaffaqiyatli o'zgartirildi!"
                    }
                }
            ),
            400: "Validatsiya xatosi"
        },
        security=[{'Bearer': []}]
    )
    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response({
            'message': "Parol muvaffaqiyatli o'zgartirildi!"
        }, status=status.HTTP_200_OK)


class PasswordResetRequestAPIView(APIView):
    """
    API endpoint to request password reset
    POST /api/auth/password/reset
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="Parolni tiklash uchun SMS kod yuborish",
        operation_summary="Parol tiklash (SMS yuborish)",
        tags=['Authentication'],
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['phone'],
            properties={
                'phone': openapi.Schema(type=openapi.TYPE_STRING, description='Telefon raqami'),
            }
        ),
        responses={
            200: openapi.Response(
                description="SMS kod yuborildi",
                examples={
                    "application/json": {
                        "message": "SMS kod yuborildi. 5 daqiqa amal qiladi.",
                        "otp_code": "123456"
                    }
                }
            ),
            400: "Telefon raqami topilmadi"
        }
    )
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        phone = serializer.validated_data['phone']
        
        # Generate OTP code (6 digit)
        otp_code = str(random.randint(100000, 999999))
        
        # Save OTP to cache (5 minutes)
        cache_key = f'password_reset_otp_{phone}'
        cache.set(cache_key, otp_code, timeout=300)  # 5 minutes
        
        # TODO: Send SMS here (eskicha.uz, playmobile.uz, smsuz.uz)
        # For now, return OTP in response (development only!)
        
        return Response({
            'message': "SMS kod yuborildi. 5 daqiqa amal qiladi.",
            'otp_code': otp_code  # Production da bu qatorni o'chiring!
        }, status=status.HTTP_200_OK)


class PasswordResetConfirmAPIView(APIView):
    """
    API endpoint to confirm password reset with OTP
    POST /api/auth/password/reset/confirm
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="SMS kod bilan parolni yangilash",
        operation_summary="Parol tiklash (tasdiqlash)",
        tags=['Authentication'],
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['phone', 'otp_code', 'new_password', 'new_password_confirm'],
            properties={
                'phone': openapi.Schema(type=openapi.TYPE_STRING, description='Telefon raqami'),
                'otp_code': openapi.Schema(type=openapi.TYPE_STRING, description='SMS kod'),
                'new_password': openapi.Schema(type=openapi.TYPE_STRING, description='Yangi parol'),
                'new_password_confirm': openapi.Schema(type=openapi.TYPE_STRING, description='Yangi parol (takror)'),
            }
        ),
        responses={
            200: openapi.Response(
                description="Parol muvaffaqiyatli o'zgartirildi",
                examples={
                    "application/json": {
                        "message": "Parol muvaffaqiyatli tiklandi!"
                    }
                }
            ),
            400: "Validatsiya xatosi yoki noto'g'ri kod"
        }
    )
    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        phone = serializer.validated_data['phone']
        otp_code = serializer.validated_data['otp_code']
        new_password = serializer.validated_data['new_password']
        
        # Check OTP from cache
        cache_key = f'password_reset_otp_{phone}'
        saved_otp = cache.get(cache_key)
        
        if not saved_otp:
            return Response({
                'error': "SMS kod muddati o'tgan. Qaytadan so'rang."
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if saved_otp != otp_code:
            return Response({
                'error': "SMS kod noto'g'ri."
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Update password
        try:
            user = User.objects.get(phone=phone)
            user.set_password(new_password)
            user.save()
            
            # Delete OTP from cache
            cache.delete(cache_key)
            
            return Response({
                'message': "Parol muvaffaqiyatli tiklandi!"
            }, status=status.HTTP_200_OK)
            
        except User.DoesNotExist:
            return Response({
                'error': "Foydalanuvchi topilmadi."
            }, status=status.HTTP_400_BAD_REQUEST)


class LogoutAPIView(APIView):
    """
    API endpoint to logout (blacklist refresh token)
    POST /api/auth/logout
    """
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(
        operation_description="Tizimdan chiqish (tokenni bekor qilish)",
        operation_summary="Logout",
        tags=['Authentication'],
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['refresh'],
            properties={
                'refresh': openapi.Schema(type=openapi.TYPE_STRING, description='Refresh token'),
            }
        ),
        responses={
            200: openapi.Response(
                description="Tizimdan muvaffaqiyatli chiqdingiz",
                examples={
                    "application/json": {
                        "message": "Tizimdan muvaffaqiyatli chiqdingiz!"
                    }
                }
            ),
            400: "Token noto'g'ri"
        },
        security=[{'Bearer': []}]
    )
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response({
            'message': "Tizimdan muvaffaqiyatli chiqdingiz!"
        }, status=status.HTTP_200_OK)