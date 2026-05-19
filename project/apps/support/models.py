from django.db import models
from django.conf import settings


class SupportTicket(models.Model):
    CATEGORIES = [
        ("BILLING", "Billing"),
        ("RIDE_ISSUE", "Ride Issue"),
        ("ACCOUNT", "Account"),
        ("OTHER", "Other"),
    ]
    STATUSES = [("OPEN", "Open"), ("IN_PROGRESS", "In Progress"), ("RESOLVED", "Resolved")]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="support_tickets",
    )
    ride = models.ForeignKey("rides.Ride", on_delete=models.SET_NULL, null=True, blank=True)
    subject = models.CharField(max_length=255)
    category = models.CharField(max_length=20, choices=CATEGORIES, default="OTHER")
    status = models.CharField(max_length=20, choices=STATUSES, default="OPEN")
    messages = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = "support"
        ordering = ["-created_at"]


class FAQ(models.Model):
    question = models.CharField(max_length=500)
    answer = models.TextField()
    category = models.CharField(max_length=50, blank=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "support"
        ordering = ["order"]
