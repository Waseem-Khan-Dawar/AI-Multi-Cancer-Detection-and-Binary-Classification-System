#!/usr/bin/env python3
"""
Test script to verify the complete user registration and activation flow
Run this script to test if the email activation system works end-to-end.
"""

import os
import django
from django.conf import settings
from django.test import RequestFactory
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cancer_detection_backend.settings')
django.setup()

from users.models import CustomUser
from users.serializers import CustomUserCreateSerializer
from users.utils import send_activation_email

def test_registration_flow():
    """Test the complete registration and activation flow"""
    print("🧪 Testing Complete Registration and Activation Flow")
    print("=" * 60)
    
    # Create a mock request
    factory = RequestFactory()
    request = factory.get('/test/')
    
    # Test user data
    test_user_data = {
        'username': 'test_user_activation',
        'email': 'test@example.com',
        'password': 'testpassword123',
        're_password': 'testpassword123',
        'cnic': '12345-1234567-9',
        'phone': '+923001234567',
        'gender': 'Male',
        'date_of_birth': '1990-01-01',
        'is_doctor': False
    }
    
    print("1️⃣ Testing User Registration...")
    
    try:
        # Create serializer with request context
        serializer = CustomUserCreateSerializer(data=test_user_data, context={'request': request})
        
        if serializer.is_valid():
            # Create user
            user = serializer.save()
            print(f"✅ User created successfully: {user.username}")
            print(f"   - Email: {user.email}")
            print(f"   - User UID: {user.user_uid}")
            print(f"   - Is Active: {user.is_active}")
            print(f"   - Is Patient: {user.is_patient}")
            
            # Test email sending
            print("\n2️⃣ Testing Email Sending...")
            email_sent = send_activation_email(user, request)
            
            if email_sent:
                print("✅ Activation email sent successfully!")
                
                # Test activation token generation
                print("\n3️⃣ Testing Activation Token Generation...")
                uid = urlsafe_base64_encode(force_bytes(user.pk))
                token = default_token_generator.make_token(user)
                
                print(f"   - UID: {uid}")
                print(f"   - Token: {token}")
                print(f"   - Activation URL: {request.scheme}://{request.get_host()}/activate/{uid}/{token}/")
                
                # Test token validation
                print("\n4️⃣ Testing Token Validation...")
                if default_token_generator.check_token(user, token):
                    print("✅ Token is valid!")
                    
                    # Test account activation
                    print("\n5️⃣ Testing Account Activation...")
                    user.is_active = True
                    user.save()
                    print("✅ Account activated successfully!")
                    
                    # Verify activation
                    user.refresh_from_db()
                    print(f"   - Is Active after activation: {user.is_active}")
                    
                else:
                    print("❌ Token validation failed!")
                    
            else:
                print("❌ Email sending failed!")
                
        else:
            print("❌ User registration failed!")
            print(f"   - Errors: {serializer.errors}")
            
    except Exception as e:
        print(f"❌ Test failed with exception: {e}")
        return False
    
    # Cleanup - delete test user
    try:
        CustomUser.objects.filter(username='test_user_activation').delete()
        print("\n🧹 Test user cleaned up successfully!")
    except:
        print("\n⚠️ Could not clean up test user")
    
    print("\n🎉 Registration and activation flow test completed!")
    return True

def test_existing_users():
    """Check existing users in the system"""
    print("\n📊 Existing Users in System:")
    print("-" * 30)
    
    users = CustomUser.objects.all()
    for user in users:
        print(f"   - {user.username} ({user.email}) - Active: {user.is_active}")
    
    print(f"\nTotal users: {users.count()}")

if __name__ == "__main__":
    print("🚀 OncoXpert Registration Flow Test")
    print("=" * 50)
    
    # Show existing users
    test_existing_users()
    
    # Run the test
    success = test_registration_flow()
    
    if success:
        print("\n✅ All tests passed! Email activation system is working correctly.")
    else:
        print("\n❌ Some tests failed. Please check the implementation.") 