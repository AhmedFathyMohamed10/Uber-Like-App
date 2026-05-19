from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from rest_framework.permissions import IsAuthenticated
from core.permissions import IsTenantAdmin
from .services import get_overview, get_rides_over_time, get_revenue_breakdown, get_top_drivers


class AnalyticsViewSet(GenericViewSet):
    permission_classes = [IsAuthenticated, IsTenantAdmin]

    @action(detail=False, methods=["get"])
    def overview(self, request):
        return Response(get_overview())

    @action(detail=False, methods=["get"])
    def rides(self, request):
        period = request.query_params.get("period", "7d")
        return Response(get_rides_over_time(period))

    @action(detail=False, methods=["get"])
    def revenue(self, request):
        period = request.query_params.get("period", "30d")
        return Response(get_revenue_breakdown(period))

    @action(detail=False, methods=["get"])
    def drivers_top(self, request):
        return Response(get_top_drivers())
