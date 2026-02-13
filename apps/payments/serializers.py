from rest_framework import serializers

from apps.orders.models import Order

from .models import PaymentProvider, Transaction


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = [
            "id",
            "order",
            "provider",
            "amount",
            "status",
            "provider_txn_id",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "status", "provider_txn_id", "created_at", "updated_at"]


class PaymentCreateSerializer(serializers.Serializer):
    order_id = serializers.PrimaryKeyRelatedField(queryset=Order.objects.all(), source="order")
    provider = serializers.ChoiceField(choices=PaymentProvider.choices)
    amount = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=0)
