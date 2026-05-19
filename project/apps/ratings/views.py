from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from rest_framework.permissions import IsAuthenticated
from .serializers import RatingCreateSerializer, RatingSerializer
from .services import submit_rating, get_my_ratings


class RatingViewSet(GenericViewSet):
    serializer_class = None

    def get_serializer_class(self):
        if self.action == "create":
            return RatingCreateSerializer
        return RatingSerializer

    @action(detail=False, methods=["post"])
    def create(self, request):
        serializer = RatingCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            rating = submit_rating(
                user=request.user,
                **serializer.validated_data,
            )
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(RatingSerializer(rating).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["get"])
    def me(self, request):
        ratings = get_my_ratings(request.user)
        return Response(RatingSerializer(ratings, many=True).data)
