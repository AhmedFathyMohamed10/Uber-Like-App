from rest_framework import serializers
from .models import Tenant, Domain


class TenantRegisterSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    domain = serializers.CharField(max_length=255)
    plan = serializers.ChoiceField(choices=["BASIC", "PRO", "ENTERPRISE"], default="BASIC")
    admin_email = serializers.EmailField()
    admin_password = serializers.CharField(write_only=True, min_length=6)


class TenantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tenant
        fields = ("id", "name", "schema_name", "plan", "is_active", "logo_url", "primary_color", "support_email", "created_at")
        read_only_fields = ("id", "schema_name", "created_at")


class DomainSerializer(serializers.ModelSerializer):
    class Meta:
        model = Domain
        fields = ("id", "domain", "tenant", "is_primary")
