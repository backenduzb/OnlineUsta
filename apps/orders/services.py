from django.db import transaction
from rest_framework.exceptions import ValidationError

from apps.accounts.models import UserType

from .models import Order, OrderStatus, OrderStatusHistory


def _log_status_change(order, old_status, new_status, changed_by):
    if old_status != new_status:
        OrderStatusHistory.objects.create(
            order=order,
            old_status=old_status,
            new_status=new_status,
            changed_by=changed_by,
        )


@transaction.atomic
def accept_order(order: Order, master, price_agreed=None) -> Order:
    if master.user_type != UserType.MASTER:
        raise ValidationError("Only masters can accept orders.")
    if not hasattr(master, "master_profile"):
        raise ValidationError("Master profile is required to accept orders.")
    if order.status not in {OrderStatus.CREATED, OrderStatus.OFFERED}:
        raise ValidationError("Order cannot be accepted in its current status.")
    if order.master and order.master_id != master.id:
        raise ValidationError("Order already assigned to another master.")

    old_status = order.status
    order.master = master
    order.status = OrderStatus.ACCEPTED
    if price_agreed is not None:
        order.price_agreed = price_agreed
    order.save()
    _log_status_change(order, old_status, order.status, master)
    return order


@transaction.atomic
def start_order(order: Order, master) -> Order:
    if master.user_type != UserType.MASTER:
        raise ValidationError("Only masters can start orders.")
    if order.master_id != master.id:
        raise ValidationError("Only assigned master can start this order.")
    if order.status != OrderStatus.ACCEPTED:
        raise ValidationError("Order cannot be started in its current status.")

    old_status = order.status
    order.status = OrderStatus.IN_PROGRESS
    order.save()
    _log_status_change(order, old_status, order.status, master)
    return order


@transaction.atomic
def complete_order(order: Order, master) -> Order:
    if master.user_type != UserType.MASTER:
        raise ValidationError("Only masters can complete orders.")
    if order.master_id != master.id:
        raise ValidationError("Only assigned master can complete this order.")
    if order.status != OrderStatus.IN_PROGRESS:
        raise ValidationError("Order cannot be completed in its current status.")

    old_status = order.status
    order.status = OrderStatus.DONE
    order.save()
    _log_status_change(order, old_status, order.status, master)
    return order


@transaction.atomic
def cancel_order(order: Order, user) -> Order:
    if order.status in {OrderStatus.DONE, OrderStatus.CANCELLED}:
        raise ValidationError("Order cannot be cancelled in its current status.")

    if user.user_type == UserType.CLIENT:
        if order.client_id != user.id:
            raise ValidationError("You cannot cancel this order.")
        allowed = {OrderStatus.CREATED, OrderStatus.OFFERED, OrderStatus.ACCEPTED}
        if order.status not in allowed:
            raise ValidationError("Client cannot cancel at this stage.")
    elif user.user_type == UserType.MASTER:
        if order.master_id != user.id:
            raise ValidationError("You cannot cancel this order.")
        allowed = {OrderStatus.ACCEPTED, OrderStatus.IN_PROGRESS}
        if order.status not in allowed:
            raise ValidationError("Master cannot cancel at this stage.")
    else:
        raise ValidationError("You cannot cancel this order.")

    old_status = order.status
    order.status = OrderStatus.CANCELLED
    order.save()
    _log_status_change(order, old_status, order.status, user)
    return order
