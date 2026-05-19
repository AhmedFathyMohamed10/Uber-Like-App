import math
import random
import string
from decimal import Decimal


def haversine(lat1, lng1, lat2, lng2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def calculate_fare(distance_km, duration_minutes, vehicle_type):
    base_fares = {
        "ECONOMY": Decimal("5"),
        "COMFORT": Decimal("10"),
        "XL": Decimal("15"),
        "LUXURY": Decimal("25"),
        "MOTO": Decimal("3"),
    }
    per_km = {
        "ECONOMY": Decimal("2"),
        "COMFORT": Decimal("3"),
        "XL": Decimal("4"),
        "LUXURY": Decimal("6"),
        "MOTO": Decimal("1.5"),
    }
    per_min = {
        "ECONOMY": Decimal("0.5"),
        "COMFORT": Decimal("0.75"),
        "XL": Decimal("1"),
        "LUXURY": Decimal("1.5"),
        "MOTO": Decimal("0.3"),
    }

    base = base_fares.get(vehicle_type, Decimal("5"))
    dist_charge = per_km.get(vehicle_type, Decimal("2")) * Decimal(str(distance_km))
    time_charge = per_min.get(vehicle_type, Decimal("0.5")) * Decimal(str(duration_minutes))
    return base + dist_charge + time_charge


def generate_otp(length=6):
    return "".join(random.choices(string.digits, k=length))


def generate_referral_code(length=8):
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=length))
