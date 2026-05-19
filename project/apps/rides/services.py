import math
from django.db import transaction, DatabaseError
from django.utils import timezone
from django.db.models import Q
from .models import Ride
from core.exceptions import InvalidStatusTransition, NotFound, Conflict
from core.utils import haversine, calculate_fare
from apps.drivers.models import DriverProfile
from apps.notifications.services import create_notification


def request_ride(rider, pickup_address, pickup_lat, pickup_lng,
                 dropoff_address, dropoff_lat, dropoff_lng,
                 vehicle_type="ECONOMY", payment_method="WALLET", promo_code=""):
    existing_active = Ride.objects.filter(
        rider=rider,
        status__in=["REQUESTED", "ACCEPTED", "DRIVER_ARRIVED", "IN_PROGRESS"],
    ).exists()
    if existing_active:
        raise Conflict("You already have an active ride")

    distance_km = haversine(pickup_lat, pickup_lng, dropoff_lat, dropoff_lng)
    duration_minutes = (distance_km / 30) * 60  # assume 30 km/h avg
    duration_seconds = int(duration_minutes * 60)
    fare = calculate_fare(distance_km, duration_minutes, vehicle_type)

    with transaction.atomic():
        ride = Ride.objects.create(
            rider=rider,
            vehicle_type=vehicle_type,
            pickup_address=pickup_address,
            pickup_lat=pickup_lat,
            pickup_lng=pickup_lng,
            dropoff_address=dropoff_address,
            dropoff_lat=dropoff_lat,
            dropoff_lng=dropoff_lng,
            status="REQUESTED",
            fare=fare,
            distance_km=round(distance_km, 2),
            duration_seconds=duration_seconds,
            payment_method=payment_method,
            promo_code=promo_code,
        )

    create_notification(
        user=rider,
        type_="RIDE_REQUESTED",
        title="Ride Requested",
        body=f"Your ride from {pickup_address} has been requested.",
        data={"ride_id": str(ride.id)},
    )

    return ride


def update_ride_status(ride_id, new_status, user):
    with transaction.atomic():
        ride = Ride.objects.select_for_update().get(id=ride_id)
        if not ride.can_transition_to(new_status):
            raise InvalidStatusTransition(ride.status, new_status)

        if new_status == "ACCEPTED" and user.role != "DRIVER":
            raise Conflict("Only drivers can accept rides")
        if new_status in ("DRIVER_ARRIVED", "IN_PROGRESS", "COMPLETED") and ride.driver != user:
            raise Conflict("Not your ride")

        if new_status == "ACCEPTED":
            ride.driver = user
        elif new_status == "DRIVER_ARRIVED":
            pass
        elif new_status == "IN_PROGRESS":
            ride.started_at = timezone.now()
        elif new_status == "COMPLETED":
            ride.completed_at = timezone.now()
            driver_profile = DriverProfile.objects.filter(user=ride.driver).first()
            if driver_profile:
                driver_profile.total_trips += 1
                driver_profile.total_earnings += ride.fare
                driver_profile.save()

        ride.status = new_status
        ride.save()

    create_notification(
        user=ride.rider,
        type_="RIDE_STATUS",
        title=f"Ride {new_status.replace('_', ' ').title()}",
        body=f"Your ride status changed to {new_status}.",
        data={"ride_id": str(ride.id), "status": new_status},
    )
    if ride.driver:
        create_notification(
            user=ride.driver,
            type_="RIDE_STATUS",
            title=f"Ride {new_status.replace('_', ' ').title()}",
            body=f"Ride status changed to {new_status}.",
            data={"ride_id": str(ride.id), "status": new_status},
        )

    return ride


def cancel_ride(ride_id, user, reason=""):
    with transaction.atomic():
        ride = Ride.objects.select_for_update().get(id=ride_id)
        if ride.rider != user and ride.driver != user:
            raise Conflict("Not your ride")
        if not ride.can_transition_to("CANCELLED"):
            raise InvalidStatusTransition(ride.status, "CANCELLED")

        ride.status = "CANCELLED"
        ride.cancellation_reason = reason
        ride.cancelled_by = user.role
        ride.save()

    return ride


def get_active_ride(user):
    return Ride.objects.filter(
        Q(rider=user) | Q(driver=user),
        status__in=["REQUESTED", "ACCEPTED", "DRIVER_ARRIVED", "IN_PROGRESS"],
    ).first()


def get_ride_history(user, page=1, per_page=20):
    rides = Ride.objects.filter(
        Q(rider=user) | Q(driver=user),
    ).order_by("-created_at")
    return rides
