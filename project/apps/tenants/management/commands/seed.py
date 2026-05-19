from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django_tenants.utils import schema_context
from apps.tenants.models import Tenant, Domain
from apps.drivers.models import DriverProfile
from apps.payments.models import Wallet
from apps.users.models import User as UserModel
from django.utils import timezone
from core.utils import generate_referral_code

User = get_user_model()


class Command(BaseCommand):
    help = "Seed demo tenant and users"

    def handle(self, *args, **options):
        self.stdout.write("Seeding demo data...")

        with schema_context("public"):
            tenant, created = Tenant.objects.get_or_create(
                schema_name="demo",
                defaults={
                    "name": "RideEG Demo",
                    "plan": "PRO",
                    "is_active": True,
                    "primary_color": "#00C897",
                    "support_email": "support@demo.rideg.com",
                },
            )
            Domain.objects.get_or_create(
                domain="localhost",
                tenant=tenant,
                defaults={"is_primary": True},
            )
            if created:
                self.stdout.write(f"Created tenant: {tenant.name}")
            else:
                self.stdout.write(f"Tenant already exists: {tenant.name}")

        with schema_context("demo"):
            if User.objects.filter(email="admin@rideg.com").exists():
                self.stdout.write("Demo users already exist, skipping.")
                return

            admin = User.objects.create_superuser(
                email="admin@rideg.com",
                phone_number="+201000000000",
                full_name="Admin User",
                password="admin123",
            )
            admin.is_verified = True
            admin.save()

            rider = User.objects.create_user(
                email="rider@rideg.com",
                phone_number="+201000000001",
                full_name="Ahmed Rider",
                password="rider123",
                role="RIDER",
            )
            rider.referral_code = generate_referral_code()
            rider.is_verified = True
            rider.save()

            Wallet.objects.get_or_create(user=rider, defaults={"balance": 500.00})

            driver_user = User.objects.create_user(
                email="driver@rideg.com",
                phone_number="+201000000002",
                full_name="Mohamed Driver",
                password="driver123",
                role="DRIVER",
            )
            driver_user.is_verified = True
            driver_user.save()

            DriverProfile.objects.create(
                user=driver_user,
                vehicle_type="ECONOMY",
                vehicle_model="Toyota Corolla 2023",
                plate_number="ABC 1234",
                vehicle_color="White",
                license_number="LIC-001",
                is_approved=True,
                current_lat=30.0444,
                current_lng=31.2357,
            )

            Wallet.objects.get_or_create(user=driver_user, defaults={"balance": 0.00})

            self.stdout.write(self.style.SUCCESS(
                "Demo data seeded:\n"
                "  Tenant: demo (localhost)\n"
                "  Admin: admin@rideg.com / admin123\n"
                "  Rider: rider@rideg.com / rider123 (wallet: 500 EGP)\n"
                "  Driver: driver@rideg.com / driver123 (online, Cairo)"
            ))
