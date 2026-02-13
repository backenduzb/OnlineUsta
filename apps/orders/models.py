from django.conf import settings
from django.db import models

from common.models import TimeStampedModel


class OrderStatus(models.TextChoices):
    CREATED = "CREATED", "Created"
    OFFERED = "OFFERED", "Offered"
    ACCEPTED = "ACCEPTED", "Accepted"
    IN_PROGRESS = "IN_PROGRESS", "In progress"
    DONE = "DONE", "Done"
    CANCELLED = "CANCELLED", "Cancelled"


class PaymentStatus(models.TextChoices):
    UNPAID = "UNPAID", "Unpaid"
    PAID = "PAID", "Paid"


class Order(TimeStampedModel):
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="client_orders",
    )
    master = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="master_orders",
        null=True,
        blank=True,
    )
    profession = models.ForeignKey(
        "catalogs.Profession", on_delete=models.PROTECT, related_name="orders"
    )
    region = models.ForeignKey(
        "regions.Region", on_delete=models.PROTECT, related_name="orders"
    )
    city = models.ForeignKey(
        "regions.City", on_delete=models.PROTECT, related_name="orders"
    )
    address_text = models.CharField(max_length=255)
    description = models.TextField()
    scheduled_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=16, choices=OrderStatus.choices, default=OrderStatus.CREATED
    )
    price_agreed = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    payment_status = models.CharField(
        max_length=8, choices=PaymentStatus.choices, default=PaymentStatus.UNPAID
    )

    def __str__(self):
        return f"Order {self.id} - {self.client}"


class OrderStatusHistory(models.Model):
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="status_history"
    )
    old_status = models.CharField(max_length=16, choices=OrderStatus.choices)
    new_status = models.CharField(max_length=16, choices=OrderStatus.choices)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.order_id}: {self.old_status} -> {self.new_status}"
