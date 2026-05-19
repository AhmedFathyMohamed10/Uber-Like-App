from django.urls import path
from .views import DriverViewSet

urlpatterns = [
    path("register/", DriverViewSet.as_view({"post": "register"}), name="driver-register"),
    path("status/", DriverViewSet.as_view({"patch": "status"}), name="driver-status"),
    path("nearby/", DriverViewSet.as_view({"get": "nearby"}), name="driver-nearby"),
    path("me/", DriverViewSet.as_view({"get": "me"}), name="driver-me"),
    path("me/stats/", DriverViewSet.as_view({"get": "stats"}), name="driver-stats"),
    path("me/earnings/", DriverViewSet.as_view({"get": "stats"}), name="driver-earnings"),
]
