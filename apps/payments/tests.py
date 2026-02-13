from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import UserType
from apps.catalogs.models import Profession
from apps.orders.models import Order, PaymentStatus
from apps.regions.models import City, Region

User = get_user_model()


class PaymentWebhookTests(TestCase):
    def setUp(self):
        self.api = APIClient()
        self.region = Region.objects.create(name="Tashkent")
        self.city = City.objects.create(name="Yunusobod", region=self.region)
        self.profession = Profession.objects.create(name="Santexnik")
        self.client_user = User.objects.create_user(
            username="client", password="pass123", user_type=UserType.CLIENT
        )
        self.order = Order.objects.create(
            client=self.client_user,
            profession=self.profession,
            region=self.region,
            city=self.city,
            address_text="Street 1",
            description="Fix pipe",
        )

    def test_webhook_idempotency(self):
        payload = {
            "provider_txn_id": "txn_123",
            "order_id": self.order.id,
            "amount": "100000",
            "status": "PAID",
        }
        resp1 = self.api.post("/api/payments/webhook/payme/", payload, format="json")
        self.assertEqual(resp1.status_code, 200)
        resp2 = self.api.post("/api/payments/webhook/payme/", payload, format="json")
        self.assertEqual(resp2.status_code, 200)
        self.order.refresh_from_db()
        self.assertEqual(self.order.payment_status, PaymentStatus.PAID)
