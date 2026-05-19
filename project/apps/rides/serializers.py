from rest_framework import serializers
from .models import Ride


class RideRequestSerializer(serializers.Serializer):
    pickup_address = serializers.CharField(max_length=500)
    pickup_lat = serializers.FloatField()
    pickup_lng = serializers.FloatField()
    dropoff_address = serializers.CharField(max_length=500)
    dropoff_lat = serializers.FloatField()
    dropoff_lng = serializers.FloatField()
    vehicle_type = serializers.ChoiceField(choices=["ECONOMY", "COMFORT", "XL", "LUXURY", "MOTO"], default="ECONOMY")
    payment_method = serializers.ChoiceField(choices=["CASH", "WALLET", "CARD"], default="WALLET")
    promo_code = serializers.CharField(max_length=50, required=False, allow_blank=True)


class RideStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=[
        "ACCEPTED", "DRIVER_ARRIVED", "IN_PROGRESS", "COMPLETED",
    ])


class RideCancelSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=500, required=False, allow_blank=True)


class RideSerializer(serializers.ModelSerializer):
    rider_name = serializers.CharField(source="rider.full_name", read_only=True)
    driver_name = serializers.CharField(source="driver.full_name", read_only=True, default="")

    class Meta:
        model = Ride
        fields = (
            "id", "rider", "rider_name", "driver", "driver_name",
            "vehicle_type", "pickup_address", "pickup_lat", "pickup_lng",
            "dropoff_address", "dropoff_lat", "dropoff_lng",
            "status", "fare", "distance_km", "duration_seconds",
            "promo_code", "discount_amount", "payment_method",
            "started_at", "completed_at",
            "cancellation_reason", "cancelled_by",
            "created_at", "updated_at",
        )
        read_only_fields = (
            "id", "rider", "driver", "status", "fare", "distance_km",
            "duration_seconds", "discount_amount", "started_at",
            "completed_at", "created_at", "updated_at",
        )


class RideReportSerializer(serializers.Serializer):
    issue = serializers.CharField(max_length=1000)
