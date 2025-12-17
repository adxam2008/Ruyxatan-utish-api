from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import User, UserProfile


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for UserProfile model"""
    
    class Meta:
        model = UserProfile
        fields = [
            'first_name',
            'last_name',
            'avatar',
            'bio',
            'date_of_birth',
            'address',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    
    profile = UserProfileSerializer(read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id',
            'phone',
            'email',
            'status',
            'date_joined',
            'profile'
        ]
        read_only_fields = ['id', 'status', 'date_joined']


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )
    
    class Meta:
        model = User
        fields = ['phone', 'email', 'password', 'password_confirm']
    
    def validate_phone(self, value):
        """Validate phone uniqueness"""
        if User.objects.filter(phone=value).exists():
            raise serializers.ValidationError("Bu telefon raqami allaqachon ro'yxatdan o'tgan.")
        return value
    
    def validate(self, attrs):
        """Validate password confirmation"""
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({
                "password": "Parollar mos kelmadi."
            })
        return attrs
    
    def create(self, validated_data):
        """Create user with pending_bot status"""
        validated_data.pop('password_confirm')
        
        user = User.objects.create_user(
            phone=validated_data['phone'],
            email=validated_data.get('email', ''),
            password=validated_data['password'],
            status='pending_bot'
        )
        
        return user


class LoginSerializer(serializers.Serializer):
    """Serializer for user login"""
    
    phone = serializers.CharField(required=True)
    password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )
    
    def validate(self, attrs):
        """Validate user credentials"""
        phone = attrs.get('phone')
        password = attrs.get('password')
        
        if phone and password:
            # Try to get user by phone
            try:
                user = User.objects.get(phone=phone)
            except User.DoesNotExist:
                raise serializers.ValidationError("Telefon raqami yoki parol noto'g'ri.")
            
            # Check password
            if not user.check_password(password):
                raise serializers.ValidationError("Telefon raqami yoki parol noto'g'ri.")
            
            # Check if user is blocked
            if user.status == 'blocked':
                raise serializers.ValidationError("Sizning hisobingiz bloklangan.")
            
            attrs['user'] = user
        else:
            raise serializers.ValidationError("Telefon raqami va parol talab qilinadi.")
        
        return attrs


class ProfileUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user profile"""
    
    first_name = serializers.CharField(source='profile.first_name', required=False)
    last_name = serializers.CharField(source='profile.last_name', required=False)
    avatar = serializers.ImageField(source='profile.avatar', required=False, allow_null=True)
    bio = serializers.CharField(source='profile.bio', required=False, allow_blank=True)
    date_of_birth = serializers.DateField(source='profile.date_of_birth', required=False, allow_null=True)
    address = serializers.CharField(source='profile.address', required=False, allow_blank=True)
    
    class Meta:
        model = User
        fields = [
            'email',
            'first_name',
            'last_name',
            'avatar',
            'bio',
            'date_of_birth',
            'address'
        ]
    
    def update(self, instance, validated_data):
        """Update user and profile data"""
        profile_data = validated_data.pop('profile', {})
        
        # Update user fields
        instance.email = validated_data.get('email', instance.email)
        instance.save()
        
        # Update profile fields
        profile = instance.profile
        for attr, value in profile_data.items():
            setattr(profile, attr, value)
        profile.save()
        
        return instance


# ==================== YANGI QISMLAR ====================

class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for changing password"""
    
    old_password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )
    new_password = serializers.CharField(
        required=True,
        write_only=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    new_password_confirm = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )
    
    def validate_old_password(self, value):
        """Validate old password"""
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Eski parol noto'g'ri.")
        return value
    
    def validate(self, attrs):
        """Validate new password confirmation"""
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError({
                "new_password": "Yangi parollar mos kelmadi."
            })
        return attrs
    
    def save(self, **kwargs):
        """Change the password"""
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user


class PasswordResetRequestSerializer(serializers.Serializer):
    """Serializer for requesting password reset"""
    
    phone = serializers.CharField(required=True)
    
    def validate_phone(self, value):
        """Validate phone exists"""
        try:
            user = User.objects.get(phone=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("Bu telefon raqami ro'yxatdan o'tmagan.")
        return value


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Serializer for confirming password reset"""
    
    phone = serializers.CharField(required=True)
    otp_code = serializers.CharField(required=True, max_length=6)
    new_password = serializers.CharField(
        required=True,
        write_only=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    new_password_confirm = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )
    
    def validate(self, attrs):
        """Validate password confirmation"""
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError({
                "new_password": "Parollar mos kelmadi."
            })
        return attrs


class LogoutSerializer(serializers.Serializer):
    """Serializer for logout"""
    
    refresh = serializers.CharField(required=True)
    
    def validate(self, attrs):
        """Validate refresh token"""
        self.token = attrs['refresh']
        return attrs
    
    def save(self, **kwargs):
        """Blacklist the refresh token"""
        try:
            from rest_framework_simplejwt.tokens import RefreshToken
            token = RefreshToken(self.token)
            token.blacklist()
        except Exception as e:
            raise serializers.ValidationError("Token noto'g'ri yoki muddati o'tgan.")