from django.urls import path
from .views import AnalyticsViewSet

urlpatterns = [
    path("overview/", AnalyticsViewSet.as_view({"get": "overview"}), name="analytics-overview"),
    path("rides/", AnalyticsViewSet.as_view({"get": "rides"}), name="analytics-rides"),
    path("revenue/", AnalyticsViewSet.as_view({"get": "revenue"}), name="analytics-revenue"),
    path("drivers/top/", AnalyticsViewSet.as_view({"get": "drivers_top"}), name="analytics-drivers-top"),
]
