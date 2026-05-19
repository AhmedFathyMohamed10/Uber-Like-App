from django.urls import path
from .views import RatingViewSet

urlpatterns = [
    path("", RatingViewSet.as_view({"post": "create"}), name="rating-create"),
    path("me/", RatingViewSet.as_view({"get": "me"}), name="rating-me"),
]
