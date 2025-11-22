#!/usr/bin/env python3
"""
SSL Troubleshooting Script for OncoXpert Email System
This script helps diagnose and fix SSL certificate issues with Gmail SMTP.
"""

import os
import django
import ssl
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cancer_detection_backend.settings')
django.setup()

from django.conf import settings

def test_ssl_connection(method_name, host, port, use_tls=True, use_ssl=False, ssl_context=None):
    """Test SSL connection with different methods"""
    print(f"\n🔧 Testing {method_name}...")
    
    try:
        if use_ssl:
            # Use SSL connection
            server = smtplib.SMTP_SSL(host, port, context=ssl_context)
        else:
            # Use TLS connection
            server = smtplib.SMTP(host, port)
            if use_tls:
                server.starttls(context=ssl_context)
        
        # Try to login
        server.login(settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD)
        
        # Send test email
        msg = MIMEMultipart()
        msg['From'] = settings.EMAIL_HOST_USER
        msg['To'] = settings.EMAIL_HOST_USER
        msg['Subject'] = f"SSL Test - {method_name}"
        
        body = f"This is a test email using {method_name} method."
        msg.attach(MIMEText(body, 'plain'))
        
        server.send_message(msg)
        server.quit()
        
        print(f"✅ {method_name} - SUCCESS!")
        return True
        
    except Exception as e:
        print(f"❌ {method_name} - FAILED: {e}")
        return False

def create_ssl_contexts():
    """Create different SSL contexts for testing"""
    contexts = {}
    
    # Context 1: Default with certificate verification disabled
    context1 = ssl.create_default_context()
    context1.check_hostname = False
    context1.verify_mode = ssl.CERT_NONE
    contexts["Default (No Cert Check)"] = context1
    
    # Context 2: With additional SSL options
    context2 = ssl.create_default_context()
    context2.check_hostname = False
    context2.verify_mode = ssl.CERT_NONE
    context2.options |= ssl.OP_NO_SSLv2
    context2.options |= ssl.OP_NO_SSLv3
    contexts["Enhanced (No SSLv2/v3)"] = context2
    
    # Context 3: Minimal context
    context3 = ssl.SSLContext(ssl.PROTOCOL_TLS)
    context3.check_hostname = False
    context3.verify_mode = ssl.CERT_NONE
    contexts["Minimal TLS"] = context3
    
    return contexts

def main():
    """Main troubleshooting function"""
    print("🔍 OncoXpert SSL Email Troubleshooting")
    print("=" * 50)
    
    # Check current settings
    print(f"📧 Current Email Settings:")
    print(f"   - Backend: {settings.EMAIL_BACKEND}")
    print(f"   - Host: {settings.EMAIL_HOST}")
    print(f"   - Port: {settings.EMAIL_PORT}")
    print(f"   - Use TLS: {settings.EMAIL_USE_TLS}")
    print(f"   - Use SSL: {settings.EMAIL_USE_SSL}")
    print(f"   - User: {settings.EMAIL_HOST_USER}")
    
    # Test different configurations
    print(f"\n🧪 Testing Different SSL Configurations...")
    
    # Test 1: Current TLS configuration
    success = test_ssl_connection(
        "Current TLS (Port 587)",
        settings.EMAIL_HOST,
        587,
        use_tls=True,
        use_ssl=False
    )
    
    # Test 2: SSL configuration (Port 465)
    success2 = test_ssl_connection(
        "SSL (Port 465)",
        settings.EMAIL_HOST,
        465,
        use_tls=False,
        use_ssl=True
    )
    
    # Test 3: TLS with different SSL contexts
    contexts = create_ssl_contexts()
    
    for context_name, context in contexts.items():
        test_ssl_connection(
            f"TLS with {context_name}",
            settings.EMAIL_HOST,
            587,
            use_tls=True,
            use_ssl=False,
            ssl_context=context
        )
    
    # Test 4: SSL with different contexts
    for context_name, context in contexts.items():
        test_ssl_connection(
            f"SSL with {context_name}",
            settings.EMAIL_HOST,
            465,
            use_tls=False,
            use_ssl=True,
            ssl_context=context
        )
    
    # Provide recommendations
    print(f"\n💡 Recommendations:")
    print(f"1. If TLS (Port 587) works: Keep current configuration")
    print(f"2. If SSL (Port 465) works: Switch to SSL configuration")
    print(f"3. If SSL contexts work: Update settings.py with working context")
    print(f"4. If all fail: Check Gmail app password and 2FA settings")
    
    # Show configuration examples
    print(f"\n📝 Configuration Examples:")
    
    print(f"\nFor TLS (Port 587) - Current:")
    print(f"""
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_USE_SSL = False
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER
""")
    
    print(f"\nFor SSL (Port 465) - Alternative:")
    print(f"""
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 465
EMAIL_USE_TLS = False
EMAIL_USE_SSL = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER
""")
    
    print(f"\nFor Development (Console Backend):")
    print(f"""
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
""")

if __name__ == "__main__":
    main() 