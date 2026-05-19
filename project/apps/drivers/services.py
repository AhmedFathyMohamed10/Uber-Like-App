from django.db import transaction
from django.db.models import F, FloatField, ExpressionWrapper
from django.db.models.functions import Radians, Power, Sin, Cos, ATan2, Sqrt
from .models import DriverProfile
from core.utils import haversine


def register_driver(user, vehicle_type, vehicle_model, plate_number, vehicle_color, license_number, profile_photo=""):
    profile, created = DriverProfile.objects.get_or_create(
        user=user,
        defaults={
            "vehicle_type": vehicle_type,
            "vehicle_model": vehicle_model,
            "plate_number": plate_number,
            "vehicle_color": vehicle_color,
            "license_number": license_number,
            "profile_photo": profile_photo,
        },
    )
    if not created:
        for field, value in [
            ("vehicle_type", vehicle_type),
            ("vehicle_model", vehicle_model),
            ("plate_number", plate_number),
            ("vehicle_color", vehicle_color),
            ("license_number", license_number),
            ("profile_photo", profile_photo),
        ]:
            setattr(profile, field, value)
        profile.save()
    return profile


def toggle_status(user, is_online):
    profile = DriverProfile.objects.get(user=user)
    profile.is_online = is_online
    profile.save(update_fields=["is_online"])
    return profile


def get_nearby_drivers(lat, lng, vehicle_type=None, radius_km=5.0):
    profiles = DriverProfile.objects.filter(
        is_online=True,
        is_approved=True,
        current_lat__isnull=False,
        current_lng__isnull=False,
    )
    if vehicle_type:
        profiles = profiles.filter(vehicle_type=vehicle_type)

    results = []
    for p in profiles:
        distance = haversine(lat, lng, p.current_lat, p.current_lng)
        if distance <= radius_km:
            p.distance_km = round(distance, 2)
            results.append(p)
    results.sort(key=lambda x: x.distance_km)
    return results


def get_driver_stats(user):
    profile = DriverProfile.objects.get(user=user)
    return profile


def get_earnings(user, period="weekly"):
    profile = DriverProfile.objects.get(user=user)
    return profile
