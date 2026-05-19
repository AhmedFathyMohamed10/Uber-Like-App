from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from core.models import BaseModel


class UserManager(BaseUserManager):
    def create_user(self, phone_number, email, full_name, password=None, **extra):
        if not phone_number and not email:
            raise ValueError("Phone number or email required")
        email = self.normalize_email(email) if email else ""
        user = self.model(
            phone_number=phone_number,
            email=email,
            full_name=full_name,
            **extra,
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, email, full_name, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("role", "SUPERADMIN")
        extra.setdefault("is_verified", True)
        return self.create_user(phone_number, email, full_name, password, **extra)


class User(AbstractUser):
    class Role(models.TextChoices):
        RIDER = "RIDER", "Rider"
        DRIVER = "DRIVER", "Driver"
        TENANT_ADMIN = "TENANT_ADMIN", "Tenant Admin"
        SUPERADMIN = "SUPERADMIN", "Super Admin"

    username = None
    phone_number = models.CharField(max_length=20, unique=True, blank=True)
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=255)
    avatar = models.URLField(blank=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.RIDER)
    is_verified = models.BooleanField(default=False)
    otp_code = models.CharField(max_length=6, blank=True)
    otp_expires_at = models.DateTimeField(null=True, blank=True)
    referral_code = models.CharField(max_length=20, unique=True, null=True, blank=True)
    fcm_token = models.CharField(max_length=500, blank=True)
    locale = models.CharField(max_length=10, default="en")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    objects = UserManager()

    class Meta:
        app_label = "users"

    def __str__(self):
        return f"{self.full_name} ({self.email})"
