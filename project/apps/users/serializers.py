from rest_framework import serializers
from .models import User


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ("email", "phone_number", "full_name", "password", "role")
        extra_kwargs = {"phone_number": {"required": False}}

    def create(self, validated_data):
        password = validated_data.pop("password")
        role = validated_data.pop("role", "RIDER")
        user = User(**validated_data, role=role)
        user.set_password(password)
        user.save()
        return user


class VerifyOtpSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp_code = serializers.CharField(max_length=6)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "email", "phone_number", "full_name", "avatar", "role", "is_verified", "referral_code", "locale", "created_at")
        read_only_fields = ("id", "role", "is_verified", "referral_code", "created_at")


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField()
    new_password = serializers.CharField(min_length=6)


class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()
