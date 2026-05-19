from rest_framework import serializers
from .models import Rating


class RatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rating
        fields = ("id", "ride", "rater", "ratee", "score", "tags", "comment", "tip_amount", "created_at")
        read_only_fields = ("id", "rater", "created_at")


class RatingCreateSerializer(serializers.Serializer):
    ride_id = serializers.UUIDField()
    ratee_id = serializers.UUIDField()
    score = serializers.ChoiceField(choices=[1, 2, 3, 4, 5])
    tags = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    comment = serializers.CharField(required=False, allow_blank=True)
    tip_amount = serializers.DecimalField(max_digits=10, decimal_places=2, default=0.00)
