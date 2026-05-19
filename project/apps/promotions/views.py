from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from rest_framework.permissions import IsAuthenticated
from .serializers import ValidatePromoSerializer, PromoCodeSerializer, ReferralSerializer
from .services import validate_promo, get_active_promos


class PromoViewSet(GenericViewSet):
    serializer_class = None

    @action(detail=False, methods=["post"])
    def validate(self, request):
        serializer = ValidatePromoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            promo = validate_promo(
                serializer.validated_data["code"],
                serializer.validated_data["fare"],
            )
        except (ValueError, Exception) as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(PromoCodeSerializer(promo).data)

    @action(detail=False, methods=["get"])
    def list(self, request):
        promos = get_active_promos()
        return Response(PromoCodeSerializer(promos, many=True).data)

    @action(detail=False, methods=["get"])
    def referral(self, request):
        return Response(ReferralSerializer({
            "referral_code": request.user.referral_code or "",
            "total_earnings": 0,
        }).data)
