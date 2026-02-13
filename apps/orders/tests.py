from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import MasterProfile, UserType
from apps.catalogs.models import Profession
from apps.regions.models import City, Region

User = get_user_model()


class OrderFlowTests(TestCase):
    def setUp(self):
        self.client_api = APIClient()
        self.master_api = APIClient()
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

    def test_create_and_accept_order(self):
        self.client_api.force_authenticate(self.client_user)
        payload = {
            "profession_id": self.profession.id,
            "region_id": self.region.id,
            "city_id": self.city.id,
            "address_text": "Street 1",
            "description": "Fix pipe",
        }
        resp = self.client_api.post("/api/orders/", payload, format="json")
        self.assertEqual(resp.status_code, 201)
        order_id = resp.data.get("id")

        self.master_api.force_authenticate(self.master_user)
        resp2 = self.master_api.post(
            f"/api/orders/{order_id}/accept/", {"price_agreed": "150000"}, format="json"
        )
        self.assertEqual(resp2.status_code, 200)
        self.assertEqual(resp2.data["status"], "ACCEPTED")
