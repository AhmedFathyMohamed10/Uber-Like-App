from django.urls import path
from .views import SupportViewSet

urlpatterns = [
    path("tickets/", SupportViewSet.as_view({"post": "tickets", "get": "list_tickets"}), name="support-tickets"),
    path("tickets/<int:pk>/reply/", SupportViewSet.as_view({"post": "reply"}), name="support-reply"),
    path("faq/", SupportViewSet.as_view({"get": "faq"}), name="support-faq"),
]
