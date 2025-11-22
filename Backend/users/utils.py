from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from django.conf import settings
import ssl
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging

# Set up logging
logger = logging.getLogger(__name__)

def send_email_with_smtplib(subject, from_email, to_email, html_message, text_message, ssl_context=None):
    """
    Send email directly using smtplib with custom SSL context
    """
    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = from_email
        msg['To'] = to_email[0] if isinstance(to_email, list) else to_email
        
        # Attach parts
        part1 = MIMEText(text_message, 'plain')
        part2 = MIMEText(html_message, 'html')
        msg.attach(part1)
        msg.attach(part2)
        
        # Connect to SMTP server
        if settings.EMAIL_USE_SSL:
            server = smtplib.SMTP_SSL(settings.EMAIL_HOST, settings.EMAIL_PORT, context=ssl_context)
        else:
            server = smtplib.SMTP(settings.EMAIL_HOST, settings.EMAIL_PORT)
            if settings.EMAIL_USE_TLS:
                server.starttls(context=ssl_context)
        
        # Login and send
        server.login(settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        return True
        
    except Exception as e:
        logger.error(f"SMTPLib email sending failed: {e}")
        return False

def send_activation_email(user, request):
    """
    Send account activation email to the user.
    
    Args:
        user: CustomUser instance
        request: HTTP request object
    
    Returns:
        bool: True if email sent successfully, False otherwise
    """
    try:
        # Generate activation token and URL
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        
        # Build activation URL - ensure it works with the current URL structure
        if request.is_secure():
            scheme = 'https'
        else:
            scheme = 'http'
        
        host = request.get_host()
        activation_url = f"{scheme}://{host}/activate/{uid}/{token}/"

        # Prepare email context
        context = {
            "user": user,
            "activation_url": activation_url,
        }

        # Email details
        subject = "Activate your OncoXpert account"
        from_email = settings.DEFAULT_FROM_EMAIL
        to_email = [user.email]

        # Render email templates
        html_message = render_to_string("activation_email.html", context)
        text_message = f"""
        Hi {user.username},
        
        Thank you for registering with OncoXpert. Please click the link below to activate your account:
        
        {activation_url}
        
        This link will expire soon.
        
        Best regards,
        OncoXpert Team
        """

        # Try multiple SSL contexts for sending email
        email_sent = False
        
        # Method 1: Try with default SSL context
        if hasattr(settings, 'EMAIL_SSL_CONTEXT'):
            if send_email_with_smtplib(subject, from_email, to_email, html_message, text_message, settings.EMAIL_SSL_CONTEXT):
                email_sent = True
                logger.info(f"Activation email sent successfully to {user.email} (Method 1)")
                print(f"✅ Activation email sent successfully to {user.email}")
        
        # Method 2: Try with alternative SSL context
        if not email_sent and hasattr(settings, 'EMAIL_SSL_CONTEXT_ALT'):
            if send_email_with_smtplib(subject, from_email, to_email, html_message, text_message, settings.EMAIL_SSL_CONTEXT_ALT):
                email_sent = True
                logger.info(f"Activation email sent successfully to {user.email} (Method 2)")
                print(f"✅ Activation email sent successfully to {user.email} (fallback method)")
        
        # Method 3: Try without SSL context
        if not email_sent:
            if send_email_with_smtplib(subject, from_email, to_email, html_message, text_message, None):
                email_sent = True
                logger.info(f"Activation email sent successfully to {user.email} (Method 3)")
                print(f"✅ Activation email sent successfully to {user.email} (no SSL context)")
        
        # Method 4: Try Django's default email backend as last resort
        if not email_sent:
            try:
                email = EmailMultiAlternatives(
                    subject=subject,
                    body=text_message,
                    from_email=from_email,
                    to=to_email
                )
                email.attach_alternative(html_message, "text/html")
                email.send(fail_silently=False)
                email_sent = True
                logger.info(f"Activation email sent successfully to {user.email} (Method 4 - Django)")
                print(f"✅ Activation email sent successfully to {user.email} (Django backend)")
            except Exception as e:
                logger.error(f"Django email backend failed for {user.email}: {e}")
        
        if not email_sent:
            logger.error(f"All email sending methods failed for {user.email}")
            print(f"❌ All email sending methods failed for {user.email}")
        
        return email_sent
        
    except smtplib.SMTPAuthenticationError as e:
        logger.error(f"SMTP Authentication Error for {user.email}: {e}")
        print(f"❌ SMTP Authentication Error: {e}")
        return False
        
    except smtplib.SMTPException as e:
        logger.error(f"SMTP Error for {user.email}: {e}")
        print(f"❌ SMTP Error: {e}")
        return False
        
    except ssl.SSLError as e:
        logger.error(f"SSL Error for {user.email}: {e}")
        print(f"❌ SSL Error: {e}")
        return False
        
    except Exception as e:
        logger.error(f"Unexpected error sending activation email to {user.email}: {e}")
        print(f"❌ Email sending error: {e}")
        return False
