from rest_framework import generics, permissions
from rest_framework.exceptions import NotFound
from .models import CustomUser, DoctorProfile, PatientProfile
from .serializers import (
    CustomUserSerializer, DoctorProfileSerializer, PatientProfileSerializer, CustomUserCreateSerializer
)
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import CustomTokenObtainPairSerializer
from djoser.conf import settings as djoser_settings
from djoser.compat import get_user_email
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth import get_user_model
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect
from .utils import send_activation_email
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ObjectDoesNotExist

from djoser.compat import get_user_email
import logging
logger = logging.getLogger(__name__)

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json

class UsersListView(generics.ListAPIView):
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer
    
class UserDetailView(generics.RetrieveAPIView):
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer
    permission_classes = [permissions.IsAdminUser | permissions.IsAuthenticated]
    lookup_field = 'id'
    
    def get_object(self):
        try:
            return self.queryset.get(id=self.kwargs['id'])
        except CustomUser.DoesNotExist:
            raise NotFound("User not found.")

class RegisterUserView(generics.CreateAPIView):
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserCreateSerializer
    permission_classes = [permissions.AllowAny]
    
    def create(self, request, *args, **kwargs):
        try:
            # Log the incoming request data
            print("🔍 REGISTRATION REQUEST DEBUG:")
            print(f"📡 Method: {request.method}")
            print(f"📡 Content-Type: {request.content_type}")
            print(f"📡 Headers: {dict(request.headers)}")
            print(f"📡 Body (raw): {request.body}")
            
            # Try to parse and log the JSON data
            if request.content_type and 'application/json' in request.content_type:
                try:
                    body_data = json.loads(request.body.decode('utf-8'))
                    print(f"📋 Parsed JSON data: {json.dumps(body_data, indent=2)}")
                except Exception as e:
                    print(f"❌ JSON parsing error: {e}")
            
            # Create serializer and validate
            serializer = self.get_serializer(data=request.data)
            
            if not serializer.is_valid():
                print("❌ VALIDATION ERRORS:")
                for field, errors in serializer.errors.items():
                    print(f"   {field}: {errors}")
                
                # Return detailed error response
                return Response({
                    'detail': 'Registration failed due to validation errors',
                    'errors': serializer.errors,
                    'debug_info': {
                        'received_data': request.data,
                        'content_type': request.content_type,
                        'body_length': len(request.body) if request.body else 0
                    }
                }, status=status.HTTP_400_BAD_REQUEST)
            
            print("✅ Validation passed, creating user...")
            
            # If validation passes, create the user
            user = serializer.save()
            user.is_active = False
            user.save()
            
            print(f"✅ User created successfully: {user.username} (ID: {user.id})")
            
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            print(f"❌ UNEXPECTED ERROR: {str(e)}")
            import traceback
            print(f"❌ TRACEBACK: {traceback.format_exc()}")
            
            return Response({
                'detail': 'An unexpected error occurred during registration',
                'error': str(e),
                'debug_info': {
                    'content_type': request.content_type,
                    'body_length': len(request.body) if request.body else 0
                }
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@csrf_exempt
@require_http_methods(["POST"])
def reset_username(request):
    """
    Custom username reset endpoint that works with the custom user model
    Handles both JSON and form-encoded data
    """
    try:
        # Debug request information
        print(f"Request method: {request.method}")
        print(f"Content-Type: {request.content_type}")
        print(f"Request body (raw): {request.body}")
        print(f"Request body length: {len(request.body) if request.body else 0}")
        print(f"Request headers: {dict(request.headers)}")
        
        # Handle different content types
        email = None
        
        # Try to get email from request.POST (form data)
        if hasattr(request, 'POST') and request.POST:
            email = request.POST.get('email')
            print(f"Email from request.POST: {email}")
        
        # If not found in POST and content-type is JSON, try manual parsing
        if not email and request.content_type and 'application/json' in request.content_type:
            try:
                if request.body:
                    body_str = request.body.decode('utf-8')
                    print(f"Attempting to parse JSON from: {body_str}")
                    body_data = json.loads(body_str)
                    email = body_data.get('email')
                    print(f"Email from manual JSON parsing: {email}")
                else:
                    print("Request body is empty - cannot parse JSON")
                    return JsonResponse(
                        {
                            'detail': 'Request body is empty. Please send JSON data.',
                            'content_type': request.content_type,
                            'body_length': 0
                        }, 
                        status=400
                    )
            except (json.JSONDecodeError, UnicodeDecodeError) as e:
                print(f"JSON parsing error: {e}")
                return JsonResponse(
                    {
                        'detail': 'Invalid JSON format. Please check your request body.',
                        'error': str(e),
                        'received_body': request.body.decode('utf-8', errors='ignore') if request.body else ''
                    }, 
                    status=400
                )
        
        print(f"Final extracted email: {email}")
        
        if not email:
            return JsonResponse(
                {
                    'detail': 'Email field is required.',
                    'help': 'Send either JSON: {"email": "user@example.com"} or form data: email=user@example.com',
                    'content_type': request.content_type,
                    'body_length': len(request.body) if request.body else 0,
                    'debug_info': {
                        'post_keys': list(request.POST.keys()) if hasattr(request, 'POST') else []
                    }
                }, 
                status=400
            )
        
        # Find user by email - use filter().first() to handle multiple users
        user = CustomUser.objects.filter(email=email).first()
        if user:
            print(f"Found user: {user.username}")
        else:
            print(f"User not found for email: {email}")
            # If USERNAME_RESET_SHOW_EMAIL_NOT_FOUND is True, show success even if email doesn't exist
            if djoser_settings.USERNAME_RESET_SHOW_EMAIL_NOT_FOUND:
                return JsonResponse(
                    {'detail': 'Username reset email has been sent.'}, 
                    status=200
                )
            else:
                return JsonResponse(
                    {'email': ['User with this email address does not exist.']}, 
                    status=400
                )
        
        # For now, just return success without sending email to test the endpoint
        print(f"Would send email to: {email}")
        return JsonResponse(
            {'detail': 'Username reset email has been sent.'}, 
            status=200
        )
            
    except Exception as e:
        print(f"Error in reset_username: {e}")
        import traceback
        traceback.print_exc()
        return JsonResponse(
            {'detail': f'An error occurred: {str(e)}'}, 
            status=500
        )

class DoctorListView(generics.ListAPIView):
    queryset = DoctorProfile.objects.filter(is_verified=True)
    serializer_class = DoctorProfileSerializer
    permission_classes = [permissions.AllowAny]

class PatientListView(generics.ListAPIView):
    queryset = PatientProfile.objects.all()
    serializer_class = PatientProfileSerializer
    permission_classes = [permissions.IsAdminUser]

class DoctorDetailView(generics.RetrieveAPIView):
    queryset = DoctorProfile.objects.all()
    serializer_class = DoctorProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'id'
    
    def get_object(self):
        try:
            return DoctorProfile.objects.get(user__id=self.kwargs['id'])
        except DoctorProfile.DoesNotExist:
            raise NotFound("Doctor not found.")

    
class PatientDetailView(generics.RetrieveAPIView):
    queryset = PatientProfile.objects.all()
    serializer_class = PatientProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'id'
    
    def get_object(self):
        try:
            return PatientProfile.objects.get(user__id=self.kwargs['id'])
        except PatientProfile.DoesNotExist:
            raise NotFound("Doctor not found.")
    
    


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
    
    
User = get_user_model()

def activate_user_account(request, uid, token):
    """
    Activate user account using the provided UID and token.
    
    Args:
        request: HTTP request object
        uid: URL-safe encoded user ID
        token: Activation token
    
    Returns:
        HttpResponse: Success or error message
    """
    try:
        # Decode the UID
        uid = urlsafe_base64_decode(uid).decode()
        user = User.objects.get(pk=uid)
    except (User.DoesNotExist, ValueError, TypeError, OverflowError):
        user = None
        logger.warning(f"Invalid UID provided for activation: {uid}")

    if user is not None and default_token_generator.check_token(user, token):
        # Check if user is already activated
        if user.is_active:
            return HttpResponse(
                """
                <html>
                <head><title>Account Already Activated</title></head>
                <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                    <h2 style="color: #2563eb;">✅ Account Already Activated</h2>
                    <p>Your OncoXpert account is already active. You can now log in.</p>
                    <p><a href="/auth/jwt/create/" style="color: #2563eb;">Go to Login</a></p>
                </body>
                </html>
                """,
                content_type="text/html"
            )
        
        # Activate the user
        user.is_active = True
        user.save()
        
        logger.info(f"User account activated successfully: {user.email}")
        
        return HttpResponse(
            """
            <html>
            <head><title>Account Activated</title></head>
            <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                <h2 style="color: #10b981;">✅ Account Successfully Activated!</h2>
                <p>Welcome to OncoXpert! Your account has been activated successfully.</p>
                <p>You can now log in and start using our services.</p>
                <p><a href="/auth/jwt/create/" style="color: #2563eb; text-decoration: none; padding: 10px 20px; background-color: #f3f4f6; border-radius: 5px;">Go to Login</a></p>
                <p style="margin-top: 30px; color: #6b7280; font-size: 14px;">
                    Best regards,<br>
                    The OncoXpert Team
                </p>
            </body>
            </html>
            """,
            content_type="text/html"
        )
    else:
        logger.warning(f"Invalid activation token for user: {uid}")
        return HttpResponse(
            """
            <html>
            <head><title>Invalid Activation Link</title></head>
            <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                <h2 style="color: #ef4444;">❌ Invalid Activation Link</h2>
                <p>The activation link is invalid or has expired.</p>
                <p>Please check your email for the correct activation link or contact support.</p>
                <p style="margin-top: 30px; color: #6b7280; font-size: 14px;">
                    If you continue to have issues, please contact our support team.
                </p>
            </body>
            </html>
            """,
            content_type="text/html",
            status=400
        )
