from django.db import models
from django.conf import settings


class Ride(models.Model):
    STATUS_CHOICES = [
        ("REQUESTED", "Requested"),
        ("ACCEPTED", "Accepted"),
        ("DRIVER_ARRIVED", "Driver Arrived"),
        ("IN_PROGRESS", "In Progress"),
        ("COMPLETED", "Completed"),
        ("CANCELLED", "Cancelled"),
    ]

    VALID_TRANSITIONS = {
        "REQUESTED": ["ACCEPTED", "CANCELLED"],
        "ACCEPTED": ["DRIVER_ARRIVED", "CANCELLED"],
        "DRIVER_ARRIVED": ["IN_PROGRESS", "CANCELLED"],
        "IN_PROGRESS": ["COMPLETED"],
        "COMPLETED": [],
        "CANCELLED": [],
    }

    PAYMENT_METHODS = [
        ("CASH", "Cash"),
        ("WALLET", "Wallet"),
        ("CARD", "Card"),
    ]

    rider = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="rides_as_rider",
    )
    driver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="rides_as_driver",
    )
    vehicle_type = models.CharField(max_length=20, default="ECONOMY")
    pickup_address = models.CharField(max_length=500)
    pickup_lat = models.FloatField()
    pickup_lng = models.FloatField()
    dropoff_address = models.CharField(max_length=500)
    dropoff_lat = models.FloatField()
    dropoff_lng = models.FloatField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="REQUESTED")
    fare = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    distance_km = models.FloatField(default=0.0)
    duration_seconds = models.IntegerField(default=0)
    promo_code = models.CharField(max_length=50, blank=True)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    payment_method = models.CharField(max_length=10, choices=PAYMENT_METHODS, default="WALLET")
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    cancellation_reason = models.CharField(max_length=500, blank=True)
    cancelled_by = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = "rides"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Ride {self.id} - {self.status}"

    def can_transition_to(self, new_status):
        allowed = self.VALID_TRANSITIONS.get(self.status, [])
        return new_status in allowed
