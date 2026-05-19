from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from rest_framework.permissions import IsAuthenticated
from .models import Notification
from .serializers import NotificationSerializer
from .services import mark_as_read, mark_all_read, get_notifications


class NotificationViewSet(GenericViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request):
        notifications = get_notifications(request.user)
        page = self.paginate_queryset(notifications)
        if page is not None:
            return self.get_paginated_response(NotificationSerializer(page, many=True).data)
        return Response(NotificationSerializer(notifications, many=True).data)

    @action(detail=True, methods=["patch"])
    def read(self, request, pk=None):
        mark_as_read(pk, request.user)
        return Response({"message": "Marked as read"})

    @action(detail=False, methods=["post"])
    def read_all(self, request):
        mark_all_read(request.user)
        return Response({"message": "All marked as read"})
