from django.db import transaction
from django.db.models import Avg
from .models import Rating
from apps.drivers.models import DriverProfile
from apps.rides.models import Ride
from core.exceptions import NotFound, Conflict


def submit_rating(user, ride_id, ratee_id, score, tags=None, comment="", tip_amount=0):
    try:
        ride = Ride.objects.get(id=ride_id)
    except Ride.DoesNotExist:
        raise NotFound("Ride")

    if ride.status != "COMPLETED":
        raise Conflict("Can only rate completed rides")

    if ride.rider != user and ride.driver != user:
        raise Conflict("Not your ride")

    rating, created = Rating.objects.get_or_create(
        ride=ride,
        rater=user,
        defaults={
            "ratee_id": ratee_id,
            "score": score,
            "tags": tags or [],
            "comment": comment,
            "tip_amount": tip_amount,
        },
    )

    if not created:
        raise Conflict("You already rated this ride")

    _update_driver_rating(ride.driver)
    return rating


def _update_driver_rating(driver):
    avg = Rating.objects.filter(ratee=driver).aggregate(Avg("score"))
    avg_score = avg.get("score__avg", 5.0)
    DriverProfile.objects.filter(user=driver).update(rating=round(avg_score, 2))


def get_my_ratings(user):
    return Rating.objects.filter(ratee=user)
