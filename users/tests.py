from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from .models import User, UserProfile


class UserRegistrationTestCase(TestCase):
    """Test user registration"""
    
    def setUp(self):
        self.client = APIClient()
        self.register_url = reverse('auth-register')
        
    def test_user_registration_success(self):
        """Test successful user registration"""
        data = {
            'phone': '+998901234567',
            'email': 'test@example.com',
            'password': 'TestPass123!',
            'password_confirm': 'TestPass123!'
        }
        response = self.client.post(self.register_url, data)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('tokens', response.data)
        self.assertIn('user', response.data)
        
    def test_user_registration_duplicate_phone(self):
        """Test registration with duplicate phone"""
        User.objects.create_user(
            phone='+998901234567',
            password='TestPass123!'
        )
        
        data = {
            'phone': '+998901234567',
            'email': 'test@example.com',
            'password': 'TestPass123!',
            'password_confirm': 'TestPass123!'
        }
        response = self.client.post(self.register_url, data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class UserLoginTestCase(TestCase):
    """Test user login"""
    
    def setUp(self):
        self.client = APIClient()
        self.login_url = reverse('auth-login')
        self.user = User.objects.create_user(
            phone='+998901234567',
            password='TestPass123!',
            status='active'
        )
        
    def test_user_login_success(self):
        """Test successful login"""
        data = {
            'phone': '+998901234567',
            'password': 'TestPass123!'
        }
        response = self.client.post(self.login_url, data)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('tokens', response.data)
        
    def test_user_login_wrong_password(self):
        """Test login with wrong password"""
        data = {
            'phone': '+998901234567',
            'password': 'WrongPass123!'
        }
        response = self.client.post(self.login_url, data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ProfileTestCase(TestCase):
    """Test user profile"""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            phone='+998901234567',
            password='TestPass123!',
            status='active'
        )
        self.client.force_authenticate(user=self.user)
        self.profile_url = reverse('profile-me')
        self.update_url = reverse('profile-update')
        
    def test_get_profile(self):
        """Test getting user profile"""
        response = self.client.get(self.profile_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['phone'], '+998901234567')
        
    def test_update_profile(self):
        """Test updating user profile"""
        data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'bio': 'Test bio'
        }
        response = self.client.put(self.update_url, data)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.first_name, 'John')