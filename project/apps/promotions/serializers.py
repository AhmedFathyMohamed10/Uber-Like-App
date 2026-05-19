from rest_framework import serializers
from .models import PromoCode


class ValidatePromoSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=50)
    fare = serializers.DecimalField(max_digits=10, decimal_places=2)


class PromoCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = PromoCode
        fields = ("id", "code", "discount_type", "discount_value", "min_fare", "valid_from", "valid_until", "is_active")


class ReferralSerializer(serializers.Serializer):
    referral_code = serializers.CharField()
    total_earnings = serializers.DecimalField(max_digits=10, decimal_places=2)
