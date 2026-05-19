from django.db import transaction
from django.contrib.auth import get_user_model
from .models import Tenant, Domain

User = get_user_model()


def register_tenant(name, domain_name, plan, admin_email, admin_password):
    with transaction.atomic():
        tenant = Tenant.objects.create(
            name=name,
            schema_name=domain_name.replace(".", "_"),
            plan=plan,
        )
        Domain.objects.create(
            domain=domain_name,
            tenant=tenant,
            is_primary=True,
        )
        User = get_user_model()
        user = User.objects.create_user(
            email=admin_email,
            phone_number="",
            full_name=f"{name} Admin",
            password=admin_password,
            role="TENANT_ADMIN",
            is_verified=True,
        )
    return tenant
