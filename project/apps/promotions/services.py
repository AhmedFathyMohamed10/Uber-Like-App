from django.utils import timezone
from django.db import transaction
from .models import PromoCode, PromoUsage
from core.exceptions import NotFound


def validate_promo(code, fare):
    try:
        promo = PromoCode.objects.get(code=code, is_active=True)
    except PromoCode.DoesNotExist:
        raise NotFound("Promo code not found")

    now = timezone.now()
    if now < promo.valid_from or now > promo.valid_until:
        raise ValueError("Promo code has expired")

    if promo.used_count >= promo.max_uses:
        raise ValueError("Promo code usage limit reached")

    if fare < promo.min_fare:
        raise ValueError(f"Minimum fare of {promo.min_fare} required")

    return promo


def apply_promo(user, code, ride):
    with transaction.atomic():
        promo = PromoCode.objects.select_for_update().get(code=code)
        usage, created = PromoUsage.objects.get_or_create(user=user, promo=promo)
        if not created:
            raise ValueError("Promo code already used by this user")

        promo.used_count += 1
        promo.save(update_fields=["used_count"])

        if promo.discount_type == "FLAT":
            discount = min(promo.discount_value, ride.fare)
        else:
            discount = (promo.discount_value / 100) * ride.fare

        ride.discount_amount = discount
        ride.promo_code = code
        ride.save(update_fields=["discount_amount", "promo_code"])

        usage.ride = ride
        usage.save(update_fields=["ride"])

    return discount


def get_active_promos():
    now = timezone.now()
    return PromoCode.objects.filter(is_active=True, valid_from__lte=now, valid_until__gte=now)
