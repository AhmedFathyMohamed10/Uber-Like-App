from rest_framework import serializers
from .models import DriverProfile


class DriverRegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = DriverProfile
        fields = ("vehicle_type", "vehicle_model", "plate_number", "vehicle_color", "license_number", "profile_photo")


class DriverStatusSerializer(serializers.Serializer):
    is_online = serializers.BooleanField()


class DriverProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.full_name", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    phone_number = serializers.CharField(source="user.phone_number", read_only=True)
    avatar = serializers.URLField(source="user.avatar", read_only=True)

    class Meta:
        model = DriverProfile
        fields = (
            "id", "full_name", "email", "phone_number", "avatar",
            "vehicle_type", "vehicle_model", "plate_number", "vehicle_color",
            "license_number", "profile_photo", "is_online", "is_approved",
            "current_lat", "current_lng", "heading", "speed",
            "rating", "total_trips", "total_earnings", "acceptance_rate",
            "created_at",
        )
        read_only_fields = ("id", "rating", "total_trips", "total_earnings", "acceptance_rate", "is_approved", "created_at")


class NearbyDriverSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.full_name", read_only=True)
    distance_km = serializers.FloatField(read_only=True)

    class Meta:
        model = DriverProfile
        fields = ("id", "full_name", "vehicle_type", "vehicle_model", "vehicle_color",
                  "current_lat", "current_lng", "heading", "rating", "distance_km")


class DriverStatsSerializer(serializers.Serializer):
    total_trips = serializers.IntegerField()
    total_earnings = serializers.DecimalField(max_digits=12, decimal_places=2)
    rating = serializers.FloatField()
    acceptance_rate = serializers.FloatField()
    online_hours_today = serializers.FloatField()


class DriverEarningsSerializer(serializers.Serializer):
    period = serializers.CharField()
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    trips = serializers.IntegerField()
