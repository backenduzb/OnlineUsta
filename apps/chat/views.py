from django.shortcuts import get_object_or_404
from rest_framework import permissions
from rest_framework.generics import ListCreateAPIView

from apps.orders.models import Order

from .models import Message
from .serializers import MessageSerializer
from .services import get_or_create_room


class MessageListCreateView(ListCreateAPIView):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def _get_order(self):
        return get_object_or_404(Order, id=self.kwargs["order_id"])

    def _ensure_participant(self, order):
        user = self.request.user
        if order.client_id != user.id and order.master_id != user.id:
            self.permission_denied(self.request, message="Not a participant of this order.")

    def get_queryset(self):
        order = self._get_order()
        self._ensure_participant(order)
        room = get_or_create_room(order)
        return Message.objects.filter(room=room).select_related("sender").order_by(
            "created_at"
        )

    def perform_create(self, serializer):
        order = self._get_order()
        self._ensure_participant(order)
        room = get_or_create_room(order)
        serializer.save(sender=self.request.user, room=room)
