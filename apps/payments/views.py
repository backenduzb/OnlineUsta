import logging

from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.orders.models import Order, PaymentStatus

from .models import PaymentProvider, Transaction
from .serializers import PaymentCreateSerializer, TransactionSerializer
from .services import process_webhook, verify_signature

logger = logging.getLogger("payments")


class PaymentCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = PaymentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = serializer.validated_data["order"]
        provider = serializer.validated_data["provider"]
        amount = serializer.validated_data["amount"]

        if order.client_id != request.user.id:
            return Response({"detail": "Not your order."}, status=status.HTTP_403_FORBIDDEN)
        if order.payment_status == PaymentStatus.PAID:
            return Response({"detail": "Order already paid."}, status=status.HTTP_400_BAD_REQUEST)

        transaction = Transaction.objects.create(
            order=order, provider=provider, amount=amount
        )
        data = {
            "transaction": TransactionSerializer(transaction).data,
            "payment_url": "https://provider.example/redirect",
        }
        return Response(data, status=status.HTTP_201_CREATED)


class PaymeWebhookView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_scope = "webhook"

    def post(self, request):
        if not verify_signature(request, "X-PAYME-SIGNATURE", "PAYME_SECRET"):
            return Response({"detail": "Invalid signature"}, status=403)

        logger.info("Payme webhook received")
        payload = request.data if isinstance(request.data, dict) else request.data.dict()
        txn = process_webhook(PaymentProvider.PAYME, payload)
        return Response({"status": "ok", "transaction_id": txn.id})


class ClickWebhookView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_scope = "webhook"

    def post(self, request):
        if not verify_signature(request, "X-CLICK-SIGNATURE", "CLICK_SECRET"):
            return Response({"detail": "Invalid signature"}, status=403)

        logger.info("Click webhook received")
        payload = request.data if isinstance(request.data, dict) else request.data.dict()
        txn = process_webhook(PaymentProvider.CLICK, payload)
        return Response({"status": "ok", "transaction_id": txn.id})
