from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from rest_framework.permissions import IsAuthenticated
from .models import PaymentMethod
from .serializers import WalletSerializer, TopUpSerializer, TransactionSerializer, PaymentMethodSerializer
from .services import get_or_create_wallet, top_up_wallet, get_transactions


class PaymentViewSet(GenericViewSet):
    queryset = None

    def get_serializer_class(self):
        return {
            "wallet": WalletSerializer,
            "topup": TopUpSerializer,
            "transactions": TransactionSerializer,
            "methods": PaymentMethodSerializer,
        }.get(self.action, WalletSerializer)

    @action(detail=False, methods=["get"])
    def wallet(self, request):
        wallet = get_or_create_wallet(request.user)
        return Response(WalletSerializer(wallet).data)

    @action(detail=False, methods=["post"])
    def topup(self, request):
        serializer = TopUpSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        wallet = top_up_wallet(request.user, serializer.validated_data["amount"])
        return Response(WalletSerializer(wallet).data)

    @action(detail=False, methods=["get"])
    def transactions(self, request):
        txns = get_transactions(request.user)
        page = self.paginate_queryset(txns)
        if page is not None:
            return self.get_paginated_response(TransactionSerializer(page, many=True).data)
        return Response(TransactionSerializer(txns, many=True).data)

    @action(detail=False, methods=["get"])
    def methods(self, request):
        methods = PaymentMethod.objects.filter(user=request.user)
        return Response(PaymentMethodSerializer(methods, many=True).data)
