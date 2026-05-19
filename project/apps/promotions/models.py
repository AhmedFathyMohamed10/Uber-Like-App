from django.db import models
from django.conf import settings


class PromoCode(models.Model):
    DISCOUNT_TYPES = [("FLAT", "Flat"), ("PERCENT", "Percentage")]

    code = models.CharField(max_length=50, unique=True)
    discount_type = models.CharField(max_length=10, choices=DISCOUNT_TYPES)
    discount_value = models.DecimalField(max_digits=10, decimal_places=2)
    min_fare = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    max_uses = models.IntegerField(default=100)
    used_count = models.IntegerField(default=0)
    valid_from = models.DateTimeField()
    valid_until = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "promotions"


class PromoUsage(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    promo = models.ForeignKey(PromoCode, on_delete=models.CASCADE)
    ride = models.ForeignKey("rides.Ride", on_delete=models.SET_NULL, null=True)
    used_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "promotions"
        unique_together = ("user", "promo")
