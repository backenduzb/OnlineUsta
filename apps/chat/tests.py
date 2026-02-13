from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import MasterProfile, UserType
from apps.catalogs.models import Profession
from apps.orders.models import Order, OrderStatus
from apps.regions.models import City, Region

User = get_user_model()


class ChatMessageTests(TestCase):
    def setUp(self):
        self.client_api = APIClient()
        self.region = Region.objects.create(name="Tashkent")
        self.city = City.objects.create(name="Yunusobod", region=self.region)
        self.profession = Profession.objects.create(name="Santexnik")

        self.client_user = User.objects.create_user(
            username="client", password="pass123", user_type=UserType.CLIENT
        )
        self.master_user = User.objects.create_user(
            username="master", password="pass123", user_type=UserType.MASTER
        )
        MasterProfile.objects.create(
            user=self.master_user,
            profession=self.profession,
            base_price=100000,
            experience_years=3,
        )
        self.order = Order.objects.create(
            client=self.client_user,
            master=self.master_user,
            profession=self.profession,
            region=self.region,
            city=self.city,
            address_text="Street 1",
            description="Fix pipe",
            status=OrderStatus.ACCEPTED,
        )

    def test_send_message(self):
        self.client_api.force_authenticate(self.client_user)
        payload = {"text": "Hello"}
        resp = self.client_api.post(
            f"/api/chat/rooms/{self.order.id}/messages/", payload, format="json"
        )
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.data["text"], "Hello")
