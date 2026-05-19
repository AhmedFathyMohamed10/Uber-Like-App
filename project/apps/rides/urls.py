from django.urls import path
from .views import RideViewSet

urlpatterns = [
    path("request/", RideViewSet.as_view({"post": "request"}), name="ride-request"),
    path("active/", RideViewSet.as_view({"get": "active"}), name="ride-active"),
    path("history/", RideViewSet.as_view({"get": "history"}), name="ride-history"),
    path("<int:pk>/", RideViewSet.as_view({"get": "retrieve"}), name="ride-detail"),
    path("<int:pk>/status/", RideViewSet.as_view({"patch": "status"}), name="ride-status"),
    path("<int:pk>/cancel/", RideViewSet.as_view({"post": "cancel"}), name="ride-cancel"),
    path("<int:pk>/report/", RideViewSet.as_view({"post": "report"}), name="ride-report"),
]
