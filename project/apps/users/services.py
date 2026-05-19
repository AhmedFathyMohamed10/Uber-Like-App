from django.utils import timezone
from django.contrib.auth import authenticate
from datetime import timedelta
from .models import User
from core.utils import generate_otp, generate_referral_code
from rest_framework_simplejwt.tokens import RefreshToken


def register_user(email, password, full_name, phone_number="", role="RIDER"):
    user = User.objects.create_user(
        email=email,
        phone_number=phone_number,
        full_name=full_name,
        password=password,
        role=role,
    )
    user.otp_code = generate_otp()
    user.otp_expires_at = timezone.now() + timedelta(minutes=10)
    user.save(update_fields=["otp_code", "otp_expires_at"])
    print(f"[SMS MOCK] OTP for {email}: {user.otp_code}")
    return user


def verify_otp(email, otp_code):
    try:
        user = User.objects.get(email=email, otp_code=otp_code)
    except User.DoesNotExist:
        return None, "Invalid OTP code"
    if user.otp_expires_at and user.otp_expires_at < timezone.now():
        return None, "OTP expired"
    user.is_verified = True
    user.otp_code = ""
    user.otp_expires_at = None
    if not user.referral_code:
        user.referral_code = generate_referral_code()
    user.save(update_fields=["is_verified", "otp_code", "otp_expires_at", "referral_code"])
    return user, None


def login_user(email, password):
    user = authenticate(email=email, password=password)
    if not user:
        return None, None, "Invalid credentials"
    if not user.is_verified:
        return None, None, "Email not verified"
    refresh = RefreshToken.for_user(user)
    return user, str(refresh.access_token), str(refresh)


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }


def change_password(user, old_password, new_password):
    if not user.check_password(old_password):
        return False, "Old password is incorrect"
    user.set_password(new_password)
    user.save()
    return True, None


def forgot_password(email):
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return None
    user.otp_code = generate_otp()
    user.otp_expires_at = timezone.now() + timedelta(minutes=10)
    user.save(update_fields=["otp_code", "otp_expires_at"])
    print(f"[SMS MOCK] Password reset OTP for {email}: {user.otp_code}")
    return user
