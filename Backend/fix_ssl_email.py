#!/usr/bin/env python3
"""
Quick Fix Script for SSL Email Issues
This script automatically tests different SSL configurations and applies the best one.
"""

import os
import django
import ssl
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import subprocess
import sys

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cancer_detection_backend.settings')
django.setup()

from django.conf import settings

def test_email_config(host, port, use_tls, use_ssl, ssl_context=None):
    """Test email configuration"""
    try:
        if use_ssl:
            server = smtplib.SMTP_SSL(host, port, context=ssl_context)
        else:
            server = smtplib.SMTP(host, port)
            if use_tls:
                server.starttls(context=ssl_context)
        
        server.login(settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD)
        
        # Send test email
        msg = MIMEMultipart()
        msg['From'] = settings.EMAIL_HOST_USER
        msg['To'] = settings.EMAIL_HOST_USER
        msg['Subject'] = "SSL Configuration Test"
        msg.attach(MIMEText("This is a test email to verify SSL configuration.", 'plain'))
        
        server.send_message(msg)
        server.quit()
        return True
        
    except Exception as e:
        return False

def apply_configuration(config_name, settings_content):
    """Apply configuration to settings.py"""
    settings_file = 'cancer_detection_backend/settings.py'
    
    # Read current settings
    with open(settings_file, 'r') as f:
        content = f.read()
    
    # Find email settings section
    start_marker = "# ------------------------------\n# EMAIL SETTINGS"
    end_marker = "# For Development - Uncomment the line below"
    
    start_idx = content.find(start_marker)
    end_idx = content.find(end_marker)
    
    if start_idx != -1 and end_idx != -1:
        # Replace email settings section
        new_content = content[:start_idx] + settings_content + content[end_idx:]
        
        # Write back to file
        with open(settings_file, 'w') as f:
            f.write(new_content)
        
        print(f"✅ Applied {config_name} configuration")
        return True
    else:
        print(f"❌ Could not find email settings section in {settings_file}")
        return False

def main():
    """Main function to test and apply best configuration"""
    print("🔧 OncoXpert SSL Email Quick Fix")
    print("=" * 40)
    
    # Test configurations
    configurations = [
        {
            'name': 'TLS (Port 587) - Current',
            'host': 'smtp.gmail.com',
            'port': 587,
            'use_tls': True,
            'use_ssl': False,
            'settings': '''# ------------------------------
# EMAIL SETTINGS (for Gmail SMTP) - Fixed SSL Configuration
# ------------------------------

# For Production - Gmail SMTP
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_USE_SSL = False  # Don't use SSL with TLS
EMAIL_HOST_USER = 'oncoxpert.ai@gmail.com'
EMAIL_HOST_PASSWORD = 'jdyn aazf ioam ckem'  # Replace with your 16-char app password
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER

# Email timeout settings
EMAIL_TIMEOUT = 20  # 20 seconds timeout

# SSL Context settings for email - Fixed for certificate issues
import ssl
EMAIL_SSL_CONTEXT = ssl.create_default_context()
EMAIL_SSL_CONTEXT.check_hostname = False
EMAIL_SSL_CONTEXT.verify_mode = ssl.CERT_NONE

# Alternative SSL configuration for macOS certificate issues
EMAIL_SSL_CONTEXT_ALT = ssl.create_default_context()
EMAIL_SSL_CONTEXT_ALT.check_hostname = False
EMAIL_SSL_CONTEXT_ALT.verify_mode = ssl.CERT_NONE
EMAIL_SSL_CONTEXT_ALT.options |= ssl.OP_NO_SSLv2
EMAIL_SSL_CONTEXT_ALT.options |= ssl.OP_NO_SSLv3

# For Production with SSL issues - Alternative configuration
# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
# EMAIL_HOST = 'smtp.gmail.com'
# EMAIL_PORT = 465  # Use SSL port instead of TLS
# EMAIL_USE_TLS = False
# EMAIL_USE_SSL = True
# EMAIL_HOST_USER = 'oncoxpert.ai@gmail.com'
# EMAIL_HOST_PASSWORD = 'jdyn aazf ioam ckem'
# DEFAULT_FROM_EMAIL = EMAIL_HOST_USER

'''
        },
        {
            'name': 'SSL (Port 465) - Alternative',
            'host': 'smtp.gmail.com',
            'port': 465,
            'use_tls': False,
            'use_ssl': True,
            'settings': '''# ------------------------------
# EMAIL SETTINGS (for Gmail SMTP) - SSL Configuration
# ------------------------------

# For Production - Gmail SMTP with SSL
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 465
EMAIL_USE_TLS = False
EMAIL_USE_SSL = True
EMAIL_HOST_USER = 'oncoxpert.ai@gmail.com'
EMAIL_HOST_PASSWORD = 'jdyn aazf ioam ckem'  # Replace with your 16-char app password
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER

# Email timeout settings
EMAIL_TIMEOUT = 20  # 20 seconds timeout

# SSL Context settings for email - Fixed for certificate issues
import ssl
EMAIL_SSL_CONTEXT = ssl.create_default_context()
EMAIL_SSL_CONTEXT.check_hostname = False
EMAIL_SSL_CONTEXT.verify_mode = ssl.CERT_NONE

# Alternative SSL configuration for macOS certificate issues
EMAIL_SSL_CONTEXT_ALT = ssl.create_default_context()
EMAIL_SSL_CONTEXT_ALT.check_hostname = False
EMAIL_SSL_CONTEXT_ALT.verify_mode = ssl.CERT_NONE
EMAIL_SSL_CONTEXT_ALT.options |= ssl.OP_NO_SSLv2
EMAIL_SSL_CONTEXT_ALT.options |= ssl.OP_NO_SSLv3

'''
        },
        {
            'name': 'Development (Console Backend)',
            'host': None,
            'port': None,
            'use_tls': False,
            'use_ssl': False,
            'settings': '''# ------------------------------
# EMAIL SETTINGS (for Development)
# ------------------------------

# For Development - Console Backend (no actual emails sent)
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# For Production - Uncomment the lines below
# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
# EMAIL_HOST = 'smtp.gmail.com'
# EMAIL_PORT = 587
# EMAIL_USE_TLS = True
# EMAIL_USE_SSL = False
# EMAIL_HOST_USER = 'oncoxpert.ai@gmail.com'
# EMAIL_HOST_PASSWORD = 'jdyn aazf ioam ckem'
# DEFAULT_FROM_EMAIL = EMAIL_HOST_USER

'''
        }
    ]
    
    # Test each configuration
    working_configs = []
    
    for config in configurations:
        print(f"\n🧪 Testing {config['name']}...")
        
        if config['host'] is None:
            # Console backend - always works
            working_configs.append(config)
            print(f"✅ {config['name']} - WORKS (console backend)")
        else:
            # Test SMTP configuration
            if test_email_config(config['host'], config['port'], config['use_tls'], config['use_ssl']):
                working_configs.append(config)
                print(f"✅ {config['name']} - WORKS")
            else:
                print(f"❌ {config['name']} - FAILED")
    
    # Apply best configuration
    if working_configs:
        print(f"\n🎯 Found {len(working_configs)} working configuration(s)")
        
        # Prefer production configs over development
        production_configs = [c for c in working_configs if c['host'] is not None]
        
        if production_configs:
            best_config = production_configs[0]  # Use first working production config
        else:
            best_config = working_configs[0]  # Use development config if no production works
        
        print(f"📝 Applying {best_config['name']}...")
        
        if apply_configuration(best_config['name'], best_config['settings']):
            print(f"\n✅ Successfully applied {best_config['name']}")
            print(f"🔄 Please restart your Django server for changes to take effect")
            
            # Test the new configuration
            print(f"\n🧪 Testing new configuration...")
            subprocess.run([sys.executable, 'test_email.py'])
            
        else:
            print(f"❌ Failed to apply configuration")
    else:
        print(f"\n❌ No working configurations found")
        print(f"💡 Please check your Gmail app password and 2FA settings")

if __name__ == "__main__":
    main() 