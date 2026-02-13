from django.test import TestCase
from rest_framework.test import APIClient

from apps.catalogs.models import Profession
from apps.regions.models import City, Region


class RegisterTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.region = Region.objects.create(name="Tashkent")
        self.city = City.objects.create(name="Yunusobod", region=self.region)
        self.profession = Profession.objects.create(name="Santexnik")

    def test_register_master(self):
        payload = {
            "username": "master1",
            "password": "testpass123",
            "user_type": "MASTER",
            "full_name": "Master One",
            "phone": "+998901112233",
            "region_id": self.region.id,
            "city_id": self.city.id,
            "profession_id": self.profession.id,
            "base_price": "100000",
            "experience_years": 5,
        }
        resp = self.client.post("/api/auth/register/", payload, format="json")
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.data["user_type"], "MASTER")
        self.assertIsNotNone(resp.data.get("master_profile"))
