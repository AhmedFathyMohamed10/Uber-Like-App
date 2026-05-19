from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from rest_framework.permissions import AllowAny, IsAuthenticated
from .models import DriverProfile
from .serializers import (
    DriverRegisterSerializer, DriverStatusSerializer, DriverProfileSerializer,
    NearbyDriverSerializer, DriverStatsSerializer,
)
from .services import register_driver, toggle_status, get_nearby_drivers, get_driver_stats
from core.permissions import IsDriver


class DriverViewSet(GenericViewSet):
    queryset = DriverProfile.objects.all()

    def get_serializer_class(self):
        return {
            "register": DriverRegisterSerializer,
            "status": DriverStatusSerializer,
            "me": DriverProfileSerializer,
            "nearby": NearbyDriverSerializer,
            "stats": DriverStatsSerializer,
        }.get(self.action, DriverProfileSerializer)

    def get_permissions(self):
        if self.action == "register":
            return [IsAuthenticated()]
        if self.action == "nearby":
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsDriver()]

    @action(detail=False, methods=["post"])
    def register(self, request):
        serializer = DriverRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        profile = register_driver(
            user=request.user,
            **serializer.validated_data,
        )
        return Response(DriverProfileSerializer(profile).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["patch"])
    def status(self, request):
        serializer = DriverStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        profile = toggle_status(request.user, serializer.validated_data["is_online"])
        return Response(DriverProfileSerializer(profile).data)

    @action(detail=False, methods=["get"])
    def nearby(self, request):
        lat = request.query_params.get("lat")
        lng = request.query_params.get("lng")
        vehicle_type = request.query_params.get("type")
        if not lat or not lng:
            return Response({"error": "lat and lng required"}, status=status.HTTP_400_BAD_REQUEST)
        drivers = get_nearby_drivers(
            lat=float(lat),
            lng=float(lng),
            vehicle_type=vehicle_type,
        )
        serializer = NearbyDriverSerializer(drivers, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def me(self, request):
        try:
            profile = DriverProfile.objects.get(user=request.user)
        except DriverProfile.DoesNotExist:
            return Response({"error": "Driver profile not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(DriverProfileSerializer(profile).data)

    @action(detail=False, methods=["get"])
    def stats(self, request):
        profile = get_driver_stats(request.user)
        return Response(DriverStatsSerializer({
            "total_trips": profile.total_trips,
            "total_earnings": profile.total_earnings,
            "rating": profile.rating,
            "acceptance_rate": profile.acceptance_rate,
            "online_hours_today": 0,
        }).data)
