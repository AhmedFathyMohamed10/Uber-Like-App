from django.db import models
from django.conf import settings


class Rating(models.Model):
    ride = models.ForeignKey("rides.Ride", on_delete=models.CASCADE, related_name="ratings")
    rater = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ratings_given")
    ratee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ratings_received")
    score = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    tags = models.JSONField(default=list, blank=True)
    comment = models.TextField(blank=True)
    tip_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "ratings"
        unique_together = ("ride", "rater")
        ordering = ["-created_at"]
