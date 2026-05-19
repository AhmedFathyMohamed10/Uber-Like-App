from django.db import models
from django.db.models import Count, Sum, Avg
from django.utils import timezone
from datetime import timedelta
from apps.rides.models import Ride
from apps.drivers.models import DriverProfile
from apps.payments.models import Transaction
from django.contrib.auth import get_user_model

User = get_user_model()


def get_overview():
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    total_rides = Ride.objects.count()
    total_revenue = Transaction.objects.filter(type="DEBIT").aggregate(Sum("amount"))["amount__sum"] or 0
    active_drivers = DriverProfile.objects.filter(is_online=True).count()
    rides_today = Ride.objects.filter(created_at__gte=today_start).count()
    total_users = User.objects.count()

    return {
        "total_rides": total_rides,
        "total_revenue": float(total_revenue),
        "active_drivers": active_drivers,
        "rides_today": rides_today,
        "total_users": total_users,
    }


def get_rides_over_time(period="7d"):
    now = timezone.now()
    days = int(period.replace("d", ""))
    since = now - timedelta(days=days)
    rides = Ride.objects.filter(created_at__gte=since)
    # Simple aggregation by date
    from django.db.models.functions import TruncDate
    return list(rides.annotate(date=TruncDate("created_at")).values("date", "status").annotate(count=Count("id")).order_by("date"))


def get_revenue_breakdown(period="30d"):
    now = timezone.now()
    days = int(period.replace("d", ""))
    since = now - timedelta(days=days)
    txns = Transaction.objects.filter(created_at__gte=since, type="DEBIT")
    total = txns.aggregate(Sum("amount"))["amount__sum"] or 0
    from django.db.models.functions import TruncDate
    by_day = list(txns.annotate(date=TruncDate("created_at")).values("date").annotate(amount=Sum("amount")).order_by("date"))
    return {"total": float(total), "by_day": by_day}


def get_top_drivers(limit=10):
    return list(DriverProfile.objects.order_by("-total_trips")[:limit].values(
        "user__full_name", "vehicle_type", "total_trips", "rating", "total_earnings",
    ))
