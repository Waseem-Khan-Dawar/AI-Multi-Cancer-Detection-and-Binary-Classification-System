# OncoXpert Email Activation System Guide

## Overview

The OncoXpert application now includes a complete email activation system that sends account activation links to users after registration. This ensures that only users with verified email addresses can access the platform.

## How It Works

### 1. User Registration Flow

1. **User submits registration form** → `POST /users/register/`
2. **Account created with `is_active=False`** → User cannot log in yet
3. **Activation email sent automatically** → Beautiful HTML email with activation link
4. **User clicks activation link** → `GET /activate/{uid}/{token}/`
5. **Account activated** → `is_active=True`, user can now log in

### 2. Email Configuration

The system uses Gmail SMTP for sending emails:

```python
# settings.py
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_USE_SSL = False
EMAIL_HOST_USER = 'oncoxpert.ai@gmail.com'
EMAIL_HOST_PASSWORD = 'jdyn aazf ioam ckem'  # App password
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER
```

### 3. Email Template

The activation email uses a beautiful HTML template located at:

- **Template**: `templates/activation_email.html`
- **Features**: Responsive design, OncoXpert branding, clear call-to-action

## API Endpoints

### Registration

```
POST /users/register/
Content-Type: application/json

{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "securepassword123",
    "re_password": "securepassword123",
    "cnic": "12345-1234567-1",
    "phone": "+923001234567",
    "gender": "Male",
    "date_of_birth": "1990-01-01",
    "is_doctor": false
}
```

**Response**:

```json
{
  "id": 1,
  "user_uid": "UID001",
  "username": "john_doe",
  "email": "john@example.com",
  "cnic": "12345-1234567-1",
  "phone": "+923001234567",
  "gender": "Male",
  "date_of_birth": "1990-01-01",
  "is_doctor": false,
  "is_patient": true,
  "is_verified": false
}
```

### Account Activation

```
GET /activate/{uid}/{token}/
```

**Success Response**: HTML page confirming activation
**Error Response**: HTML page with error message

## Testing the Email System

### 1. Test Email Configuration

Run the test script to verify email settings:

```bash
python3 test_email.py
```

### 2. Test Registration Flow

1. Register a new user via API
2. Check console logs for email sending status
3. Check email inbox for activation link
4. Click activation link to activate account
5. Try logging in with activated account

### 3. Console Output Examples

**Successful Email Sending**:

```
✅ Activation email sent successfully to user@example.com
```

**Failed Email Sending**:

```
⚠️ Failed to send activation email to user@example.com, but user registration succeeded
❌ SMTP Authentication Error: (535, b'5.7.8 Username and Password not accepted.')
```

## Error Handling

### Email Sending Failures

- **Registration continues** even if email fails
- **User account is created** but remains inactive
- **Console logs** show detailed error information
- **No user-facing errors** during registration

### Activation Link Issues

- **Invalid/expired tokens** show user-friendly error page
- **Already activated accounts** show appropriate message
- **Missing users** handled gracefully

## Security Features

### Token Security

- **Time-limited tokens** (Django's default token generator)
- **URL-safe encoding** for UID and token
- **One-time use** activation links

### Email Security

- **TLS encryption** for email transmission
- **App passwords** instead of regular passwords
- **Secure SMTP configuration**

## Troubleshooting

### Common Issues

#### 1. Email Not Sending

**Symptoms**: Registration succeeds but no email received

**Solutions**:

- Check Gmail app password is correct
- Verify 2-factor authentication is enabled
- Check spam/junk folder
- Run `python3 test_email.py` to test configuration

#### 2. SMTP Authentication Error

**Error**: `(535, b'5.7.8 Username and Password not accepted.')`

**Solutions**:

- Generate new Gmail app password
- Ensure using app password, not regular password
- Check if Gmail account has 2FA enabled

#### 3. SSL/TLS Errors

**Error**: SSL connection errors

**Solutions**:

- Verify `EMAIL_USE_TLS = True` and `EMAIL_USE_SSL = False`
- Check firewall/network settings
- Try different port (587 for TLS, 465 for SSL)

### Development vs Production

#### Development

```python
# For testing without sending emails
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

#### Production

```python
# For actual email sending
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
```

## Monitoring and Logging

### Console Logs

The system provides detailed console output:

- ✅ Success messages
- ⚠️ Warning messages
- ❌ Error messages

### Django Logging

All email activities are logged to Django's logging system:

- `logger.info()` for successful operations
- `logger.warning()` for recoverable issues
- `logger.error()` for failures

## Future Enhancements

### Potential Improvements

1. **Email queue system** for better performance
2. **Resend activation email** functionality
3. **Email templates customization** via admin panel
4. **Email delivery tracking**
5. **Multiple email providers** support

### Configuration Options

- **Email template customization**
- **Token expiration time** adjustment
- **Email retry logic**
- **Alternative email providers** (SendGrid, Mailgun, etc.)

## Support

If you encounter issues with the email activation system:

1. **Check console logs** for detailed error messages
2. **Run the test script** to verify configuration
3. **Review this documentation** for troubleshooting steps
4. **Contact the development team** with specific error details

---

**Last Updated**: January 2025
**Version**: 1.0
**Maintainer**: OncoXpert Development Team
