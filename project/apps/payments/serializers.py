from rest_framework import serializers
from .models import Wallet, Transaction, PaymentMethod


class WalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = Wallet
        fields = ("id", "balance", "currency", "created_at")


class TopUpSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=1)


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ("id", "type", "amount", "reference", "description", "ride", "created_at")
        read_only_fields = ("id", "created_at")


class PaymentMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentMethod
        fields = ("id", "method_type", "is_default", "card_last_four", "card_brand", "created_at")
        read_only_fields = ("id", "created_at")
