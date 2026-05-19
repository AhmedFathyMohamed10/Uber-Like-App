from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from rest_framework.permissions import IsAuthenticated
from .models import Ride
from .serializers import (
    RideRequestSerializer, RideStatusSerializer, RideCancelSerializer,
    RideSerializer, RideReportSerializer,
)
from .services import (
    request_ride, update_ride_status, cancel_ride, get_active_ride, get_ride_history,
)
from core.permissions import IsRider, IsDriver, IsRiderOrDriver


class RideViewSet(GenericViewSet):
    queryset = Ride.objects.all()

    def get_serializer_class(self):
        return {
            "request": RideRequestSerializer,
            "status": RideStatusSerializer,
            "cancel": RideCancelSerializer,
            "history": RideSerializer,
            "active": RideSerializer,
            "retrieve": RideSerializer,
            "report": RideReportSerializer,
        }.get(self.action, RideSerializer)

    def get_permissions(self):
        if self.action == "request":
            return [IsAuthenticated(), IsRider()]
        if self.action in ("status",):
            return [IsAuthenticated(), IsDriver()]
        return [IsAuthenticated()]

    @action(detail=False, methods=["post"])
    def request(self, request):
        serializer = RideRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ride = request_ride(
            rider=request.user,
            **serializer.validated_data,
        )
        return Response(RideSerializer(ride).data, status=status.HTTP_201_CREATED)

    def retrieve(self, request, pk=None):
        try:
            ride = Ride.objects.get(id=pk)
        except Ride.DoesNotExist:
            return Response({"error": "Ride not found"}, status=status.HTTP_404_NOT_FOUND)
        if ride.rider != request.user and ride.driver != request.user:
            return Response({"error": "Not your ride"}, status=status.HTTP_403_FORBIDDEN)
        return Response(RideSerializer(ride).data)

    @action(detail=True, methods=["patch"])
    def status(self, request, pk=None):
        serializer = RideStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            ride = update_ride_status(pk, serializer.validated_data["status"], request.user)
        except Ride.DoesNotExist:
            return Response({"error": "Ride not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(RideSerializer(ride).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        serializer = RideCancelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            ride = cancel_ride(pk, request.user, serializer.validated_data.get("reason", ""))
        except Ride.DoesNotExist:
            return Response({"error": "Ride not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(RideSerializer(ride).data)

    @action(detail=False, methods=["get"])
    def active(self, request):
        ride = get_active_ride(request.user)
        if not ride:
            return Response({"message": "No active ride"}, status=status.HTTP_200_OK)
        return Response(RideSerializer(ride).data)

    @action(detail=False, methods=["get"])
    def history(self, request):
        rides = get_ride_history(request.user)
        page = self.paginate_queryset(rides)
        if page is not None:
            serializer = RideSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = RideSerializer(rides, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def report(self, request, pk=None):
        serializer = RideReportSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            ride = Ride.objects.get(id=pk)
        except Ride.DoesNotExist:
            return Response({"error": "Ride not found"}, status=status.HTTP_404_NOT_FOUND)
        if ride.rider != request.user and ride.driver != request.user:
            return Response({"error": "Not your ride"}, status=status.HTTP_403_FORBIDDEN)
        create_notification(
            user=None,
            type_="RIDE_REPORT",
            title="Ride Report",
            body=serializer.validated_data["issue"],
            data={"ride_id": str(ride.id)},
        )
        return Response({"message": "Report submitted"})


from apps.notifications.services import create_notification
