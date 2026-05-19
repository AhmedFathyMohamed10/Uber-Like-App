from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from rest_framework.permissions import IsAuthenticated
from .models import SupportTicket, FAQ
from .serializers import SupportTicketSerializer, TicketReplySerializer, FAQSerializer


class SupportViewSet(GenericViewSet):
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == "reply":
            return TicketReplySerializer
        if self.action == "faq":
            return FAQSerializer
        return SupportTicketSerializer

    @action(detail=False, methods=["post"])
    def tickets(self, request):
        serializer = SupportTicketSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ticket = serializer.save(user=request.user)
        return Response(SupportTicketSerializer(ticket).data, status=status.HTTP_201_CREATED)

    @tickets.mapping.get
    def list_tickets(self, request):
        tickets = SupportTicket.objects.filter(user=request.user)
        return Response(SupportTicketSerializer(tickets, many=True).data)

    @action(detail=True, methods=["post"])
    def reply(self, request, pk=None):
        try:
            ticket = SupportTicket.objects.get(id=pk, user=request.user)
        except SupportTicket.DoesNotExist:
            return Response({"error": "Ticket not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = TicketReplySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        messages = ticket.messages or []
        messages.append({
            "sender": "user",
            "message": serializer.validated_data["message"],
            "timestamp": str(timezone.now()),
        })
        ticket.messages = messages
        ticket.save(update_fields=["messages"])
        return Response(SupportTicketSerializer(ticket).data)

    @action(detail=False, methods=["get"])
    def faq(self, request):
        faqs = FAQ.objects.filter(is_active=True)
        return Response(FAQSerializer(faqs, many=True).data)


from django.utils import timezone
