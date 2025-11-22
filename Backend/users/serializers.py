# from rest_framework import serializers
# from .models import CustomUser, DoctorProfile, PatientProfile
# from djoser.serializers import UserCreateSerializer as BaseUserCreateSerializer, UserSerializer as BaseUserSerializer

# # Serializer for user registration
# class CustomUserCreateSerializer(BaseUserCreateSerializer):
#     class Meta(BaseUserCreateSerializer.Meta):
#         model = CustomUser
#         fields = (
#             'id', 'user_uid', 'username', 'email', 'password', 're_password',
#             'cnic', 'phone', 'gender', 'date_of_birth',
#         )

#     def create(self, validated_data):
#         user = super().create(validated_data)
#         user.is_patient = True
#         user.is_doctor = False
#         user.is_staff = True  # allows access to admin panel
#         user.save()
#         return user

# # Unified CustomUser serializer (used for display)
# class CustomUserSerializer(BaseUserSerializer):
#     class Meta:
#         model = CustomUser
#         fields = [
#             'id', 'user_uid', 'username', 'email', 'phone',
#             'cnic', 'gender', 'date_of_birth',
#             'is_doctor', 'is_patient', 'is_verified'
#         ]

# # Serializer for doctor profile
# class DoctorProfileSerializer(serializers.ModelSerializer):
#     user = CustomUserSerializer(read_only=True)

#     class Meta:
#         model = DoctorProfile
#         fields = ['user', 'license_number', 'is_verified']

# # Serializer for patient profile
# class PatientProfileSerializer(serializers.ModelSerializer):
#     user = CustomUserSerializer(read_only=True)

#     class Meta:
#         model = PatientProfile
#         fields = ['user', 'blood_group' , 'medical_history']




from rest_framework import serializers
from .models import CustomUser, DoctorProfile, PatientProfile
from djoser.serializers import UserCreateSerializer as BaseUserCreateSerializer, UserSerializer as BaseUserSerializer
from djoser.serializers import UserCreateSerializer as BaseUserCreateSerializer
from users.models import CustomUser

from django.contrib.auth.models import Group
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import PatientProfile  # adjust if model is somewhere else
# from .serializers import CustomUserSerializer
# from .serializers import PatientProfileSerializer 

# User Registration Serializer
# users/serializers.py

from users.models import DoctorProfile, PatientProfile  # import these

# class CustomUserCreateSerializer(BaseUserCreateSerializer):
#     is_doctor = serializers.BooleanField(default=False)

#     class Meta(BaseUserCreateSerializer.Meta):
#         model = CustomUser
#         fields = BaseUserCreateSerializer.Meta.fields + (
#             'cnic', 'phone', 'gender', 'date_of_birth', 'is_doctor',
#         )

#     def create(self, validated_data):
#         is_doctor = validated_data.pop('is_doctor', False)
#         user = super().create(validated_data)

#         if is_doctor:
#             user.is_doctor = True
#             user.is_patient = False
#         else:
#             user.is_patient = True
#             user.is_doctor = False

#         user.is_staff = True
#         user.save()

#         # Create the appropriate profile
#         if user.is_doctor:
#             DoctorProfile.objects.create(user=user)
#         else:
#             PatientProfile.objects.create(user=user)

#         return user


#     def validate(self, attrs):
#         if attrs.get('is_doctor') and attrs.get('is_patient'):
#             raise serializers.ValidationError("User cannot be both doctor and patient.")
#         return attrs

from djoser.serializers import UserCreateSerializer as BaseUserCreateSerializer
from rest_framework import serializers
from users.models import CustomUser, DoctorProfile, PatientProfile
from users.utils import send_activation_email
import logging

logger = logging.getLogger(__name__)

class CustomUserCreateSerializer(BaseUserCreateSerializer):
    is_doctor = serializers.BooleanField(default=False)
    is_patient = serializers.BooleanField(default=False)
    license_number = serializers.CharField(required=False, allow_blank=True)
    re_password = serializers.CharField(write_only=True)
    first_name = serializers.CharField(required=True)
    last_name = serializers.CharField(required=True)
    gender = serializers.CharField(required=True)
    cnic = serializers.CharField(required=True)
    phone = serializers.CharField(required=True)
    date_of_birth = serializers.DateField(required=True)

    class Meta(BaseUserCreateSerializer.Meta):
        model = CustomUser
        fields = BaseUserCreateSerializer.Meta.fields + (
            're_password', 'first_name', 'last_name', 'gender', 'cnic', 'phone',
            'date_of_birth', 'is_doctor', 'is_patient', 'license_number'
        )

    def validate(self, attrs):
        # Check password confirmation
        if attrs.get('password') != attrs.get('re_password'):
            raise serializers.ValidationError({"re_password": "Passwords do not match."})
        
        # Check role validation
        is_doctor = attrs.get('is_doctor', False)
        is_patient = attrs.get('is_patient', False)
        
        if not is_doctor and not is_patient:
            raise serializers.ValidationError({"is_doctor": "Please select whether you are a doctor or patient."})
        
        if is_doctor and is_patient:
            raise serializers.ValidationError({"is_doctor": "User cannot be both doctor and patient."})
        
        # Check license number for doctors
        if is_doctor and not attrs.get('license_number'):
            raise serializers.ValidationError({"license_number": "This field is required for doctors."})

        return attrs

    def create(self, validated_data):
        request = self.context.get("request")

        # Remove fields that don't belong to the user model
        is_doctor = validated_data.pop('is_doctor', False)
        is_patient = validated_data.pop('is_patient', False)
        license_number = validated_data.pop('license_number', None)
        re_password = validated_data.pop('re_password', None)  # Remove re_password as it's not needed
        
        # Create the user
        user = super().create(validated_data)

        # Set user properties
        user.is_doctor = is_doctor
        user.is_patient = is_patient
        user.is_staff = True  # to allow admin panel access
        user.is_active = False  # User needs to activate account
        user.save()

        # Create the appropriate profile
        if is_doctor:
            DoctorProfile.objects.create(user=user, license_number=license_number)
        else:
            PatientProfile.objects.create(user=user)

        # Send activation email with comprehensive error handling
        email_sent = False
        if request:
            try:
                email_sent = send_activation_email(user, request)
                if email_sent:
                    logger.info(f"Activation email sent successfully to {user.email}")
                    print(f"✅ Activation email sent successfully to {user.email}")
                else:
                    logger.warning(f"Failed to send activation email to {user.email}")
                    print(f"⚠️ Failed to send activation email to {user.email}, but user registration succeeded")
            except Exception as e:
                logger.error(f"Exception during email sending to {user.email}: {e}")
                print(f"❌ Email sending failed: {e}, but user registration succeeded")
                # Don't fail the registration if email fails

        # Store email status in user instance for potential use
        user._email_sent = email_sent
        
        return user


# Base User Serializer
class CustomUserSerializer(BaseUserSerializer):
    class Meta:
        model = CustomUser
        fields = [
            'id', 'user_uid', 'username', 'email', 'phone',
            'cnic', 'gender', 'date_of_birth',
            'is_doctor', 'is_patient', 'is_verified'
        ]

# Doctor Serializer
class DoctorProfileSerializer(serializers.ModelSerializer):
    user = CustomUserSerializer(read_only=True)

    class Meta:
        model = DoctorProfile
        fields = [
            'id', 'user', 'specialization', 'bio',
            'license_number', 'is_verified'
        ]

    def update(self, instance, validated_data):
        is_verified_before = instance.is_verified
        instance = super().update(instance, validated_data)

        # Check if verification changed
        if not is_verified_before and instance.is_verified:
            user = instance.user
            doctor_group, _ = Group.objects.get_or_create(name='Doctor')
            patient_group, _ = Group.objects.get_or_create(name='Patient')
            user.groups.remove(patient_group)
            user.groups.add(doctor_group)
            user.is_doctor = True
            user.is_patient = False
            user.save()

        return instance

# Patient Serializer
class PatientProfileSerializer(serializers.ModelSerializer):
    user = CustomUserSerializer(read_only=True)

    class Meta:
        model = PatientProfile
        fields = [
            'id', 'user', 'blood_group', 'medical_history'
        ]
        
        

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        user = self.user

        # Add user data first
        data = {
            "user": {
                "id": user.id,
                "user_uid": user.user_uid,
                "username": user.username,
                "email": user.email,
                "phone": user.phone,
                "cnic": user.cnic,
                "gender": user.gender,
                "date_of_birth": str(user.date_of_birth),
                "is_doctor": user.is_doctor,
                "is_patient": user.is_patient,
                "is_verified": user.is_verified
            },
            "access": data["access"],
            "refresh": data["refresh"]
        }

        return data
