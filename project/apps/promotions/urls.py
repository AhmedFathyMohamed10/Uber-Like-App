from django.urls import path
from .views import PromoViewSet

urlpatterns = [
    path("validate/", PromoViewSet.as_view({"post": "validate"}), name="promo-validate"),
    path("", PromoViewSet.as_view({"get": "list"}), name="promo-list"),
    path("referral/", PromoViewSet.as_view({"get": "referral"}), name="promo-referral"),
]
