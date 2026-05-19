from rest_framework import serializers
from .models import SupportTicket, FAQ


class SupportTicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupportTicket
        fields = ("id", "ride", "subject", "category", "status", "messages", "created_at", "updated_at")
        read_only_fields = ("id", "status", "created_at", "updated_at")


class TicketReplySerializer(serializers.Serializer):
    message = serializers.CharField(max_length=2000)


class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = ("id", "question", "answer", "category", "order")
