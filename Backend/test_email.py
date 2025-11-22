#!/usr/bin/env python3
"""
Test script to verify email functionality
Run this script to test if the email configuration is working correctly.
"""

import os
import django
from django.conf import settings

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cancer_detection_backend.settings')
django.setup()

from django.core.mail import send_mail
from django.conf import settings

def test_email_configuration():
    """Test if email configuration is working"""
    try:
        # Test email sending
        subject = "OncoXpert - Email Configuration Test"
        message = """
        This is a test email to verify that the OncoXpert email configuration is working correctly.
        
        If you receive this email, it means:
        ✅ SMTP settings are correct
        ✅ Gmail authentication is working
        ✅ Email backend is properly configured
        
        Best regards,
        OncoXpert Team
        """
        
        from_email = settings.DEFAULT_FROM_EMAIL
        recipient_list = [settings.DEFAULT_FROM_EMAIL]  # Send to yourself for testing
        
        print(f"📧 Testing email configuration...")
        print(f"From: {from_email}")
        print(f"To: {recipient_list}")
        print(f"Subject: {subject}")
        
        # Send test email
        send_mail(
            subject=subject,
            message=message,
            from_email=from_email,
            recipient_list=recipient_list,
            fail_silently=False,
        )
        
        print("✅ Test email sent successfully!")
        print("📬 Check your email inbox for the test message.")
        return True
        
    except Exception as e:
        print(f"❌ Email test failed: {e}")
        print("\n🔧 Troubleshooting tips:")
        print("1. Check if Gmail app password is correct")
        print("2. Verify EMAIL_HOST_USER and EMAIL_HOST_PASSWORD in settings.py")
        print("3. Ensure 2-factor authentication is enabled on Gmail")
        print("4. Check if Gmail allows less secure app access")
        return False

if __name__ == "__main__":
    print("🧪 OncoXpert Email Configuration Test")
    print("=" * 50)
    
    # Check email settings
    print(f"📧 Email Backend: {settings.EMAIL_BACKEND}")
    print(f"📧 Email Host: {settings.EMAIL_HOST}")
    print(f"📧 Email Port: {settings.EMAIL_PORT}")
    print(f"📧 Use TLS: {settings.EMAIL_USE_TLS}")
    print(f"📧 Use SSL: {settings.EMAIL_USE_SSL}")
    print(f"📧 From Email: {settings.DEFAULT_FROM_EMAIL}")
    print()
    
    # Run test
    success = test_email_configuration()
    
    if success:
        print("\n🎉 Email configuration is working correctly!")
        print("✅ User registration with email activation should work properly.")
    else:
        print("\n⚠️ Email configuration needs attention.")
        print("❌ User registration will work but activation emails may fail.") 