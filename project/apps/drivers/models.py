from django.db import models
from django.conf import settings


class DriverProfile(models.Model):
    VEHICLE_TYPES = [
        ("ECONOMY", "Economy"),
        ("COMFORT", "Comfort"),
        ("XL", "XL"),
        ("LUXURY", "Luxury"),
        ("MOTO", "Motorcycle"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="driver_profile",
    )
    vehicle_type = models.CharField(max_length=20, choices=VEHICLE_TYPES, default="ECONOMY")
    vehicle_model = models.CharField(max_length=100, blank=True)
    plate_number = models.CharField(max_length=20, blank=True)
    vehicle_color = models.CharField(max_length=50, blank=True)
    license_number = models.CharField(max_length=50, blank=True)
    profile_photo = models.URLField(blank=True)
    is_online = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False)
    current_lat = models.FloatField(null=True, blank=True)
    current_lng = models.FloatField(null=True, blank=True)
    heading = models.FloatField(default=0.0)
    speed = models.FloatField(default=0.0)
    rating = models.FloatField(default=5.0)
    total_trips = models.IntegerField(default=0)
    total_earnings = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    acceptance_rate = models.FloatField(default=100.0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = "drivers"

    def __str__(self):
        return f"{self.user.full_name} - {self.vehicle_type}"
