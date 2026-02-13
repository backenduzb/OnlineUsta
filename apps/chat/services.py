from django.shortcuts import get_object_or_404

from apps.orders.models import Order

from .models import Room


def get_or_create_room(order: Order) -> Room:
    room, _ = Room.objects.get_or_create(order=order)
    return room


def get_room_by_order_id(order_id: int) -> Room:
    order = get_object_or_404(Order, id=order_id)
    return get_or_create_room(order)
