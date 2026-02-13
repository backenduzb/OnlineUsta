from django.db import models

from common.models import TimeStampedModel


class PaymentProvider(models.TextChoices):
    PAYME = "PAYME", "Payme"
    CLICK = "CLICK", "Click"


class TransactionStatus(models.TextChoices):
    PENDING = "PENDING", "Pending"
    PAID = "PAID", "Paid"
    CANCELLED = "CANCELLED", "Cancelled"
    FAILED = "FAILED", "Failed"


class Transaction(TimeStampedModel):
    order = models.ForeignKey(
        "orders.Order", on_delete=models.CASCADE, related_name="transactions"
    )
    provider = models.CharField(max_length=16, choices=PaymentProvider.choices)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(
        max_length=16, choices=TransactionStatus.choices, default=TransactionStatus.PENDING
    )
    provider_txn_id = models.CharField(max_length=128, unique=True, null=True, blank=True)
    raw_payload = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"{self.provider} {self.id} - {self.status}"
