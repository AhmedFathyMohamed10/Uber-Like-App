from django.db import models
from django_tenants.models import TenantMixin, DomainMixin


class Tenant(TenantMixin):
    PLAN_CHOICES = [
        ("BASIC", "Basic"),
        ("PRO", "Pro"),
        ("ENTERPRISE", "Enterprise"),
    ]

    name = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)
    plan = models.CharField(max_length=20, choices=PLAN_CHOICES, default="BASIC")
    logo_url = models.URLField(blank=True)
    primary_color = models.CharField(max_length=7, default="#00C897")
    support_email = models.EmailField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    auto_create_schema = True

    class Meta:
        app_label = "tenants"

    def __str__(self):
        return self.name


class Domain(DomainMixin):
    class Meta:
        app_label = "tenants"

    def __str__(self):
        return self.domain
