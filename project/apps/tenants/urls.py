from django.urls import path
from .views import TenantViewSet

urlpatterns = [
    path("register/", TenantViewSet.as_view({"post": "register"}), name="tenant-register"),
    path("me/", TenantViewSet.as_view({"get": "me", "patch": "update_me"}), name="tenant-me"),
]
