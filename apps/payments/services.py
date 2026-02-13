from decimal import Decimal, InvalidOperation

import os
from django.db import transaction
from rest_framework.exceptions import ValidationError

from apps.orders.models import Order, PaymentStatus

from .models import PaymentProvider, Transaction, TransactionStatus


def _get_amount(value):
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError):
        raise ValidationError("Invalid amount.")


def verify_signature(request, header_name, secret_env_key):
    secret = os.getenv(secret_env_key, "")
    if not secret:
        return True
    signature = request.headers.get(header_name)
    return signature == secret


@transaction.atomic
def process_webhook(provider: str, payload: dict) -> Transaction:
    provider_txn_id = payload.get("provider_txn_id") or payload.get("transaction_id")
    order_id = payload.get("order_id")
    status = payload.get("status")
    amount = _get_amount(payload.get("amount", 0))

    if not provider_txn_id:
        raise ValidationError("provider_txn_id is required.")
    if not order_id:
        raise ValidationError("order_id is required.")

    try:
        order = Order.objects.select_for_update().get(id=order_id)
    except Order.DoesNotExist:
        raise ValidationError("Order not found.")

    txn, created = Transaction.objects.select_for_update().get_or_create(
        provider=provider,
        provider_txn_id=provider_txn_id,
        defaults={
            "order": order,
            "amount": amount,
            "status": TransactionStatus.PENDING,
            "raw_payload": payload,
        },
    )

    if not created:
        txn.raw_payload = payload

    status_upper = str(status).upper()
    if status_upper in {"PAID", "SUCCESS"}:
        if txn.status != TransactionStatus.PAID:
            txn.status = TransactionStatus.PAID
            order.payment_status = PaymentStatus.PAID
            order.save(update_fields=["payment_status"])
    elif status_upper in {"CANCELLED"}:
        txn.status = TransactionStatus.CANCELLED
    elif status_upper in {"FAILED"}:
        txn.status = TransactionStatus.FAILED

    txn.save()
    return txn
