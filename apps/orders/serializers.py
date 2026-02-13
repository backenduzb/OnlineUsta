from django.contrib.auth import get_user_model
from rest_framework import serializers

from apps.catalogs.models import Profession
from apps.catalogs.serializers import ProfessionSerializer
from apps.regions.models import City, Region
from apps.regions.serializers import CitySerializer, RegionSerializer

from .models import Order, OrderStatusHistory

User = get_user_model()


class UserShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "full_name", "phone", "user_type"]


class OrderStatusHistorySerializer(serializers.ModelSerializer):
    changed_by = UserShortSerializer(read_only=True)

    class Meta:
        model = OrderStatusHistory
        fields = ["old_status", "new_status", "changed_by", "created_at"]


class OrderSerializer(serializers.ModelSerializer):
    client = UserShortSerializer(read_only=True)
    master = UserShortSerializer(read_only=True)
    profession = ProfessionSerializer(read_only=True)
    region = RegionSerializer(read_only=True)
    city = CitySerializer(read_only=True)
    status_history = OrderStatusHistorySerializer(read_only=True, many=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "client",
            "master",
            "profession",
            "region",
            "city",
            "address_text",
            "description",
            "scheduled_at",
            "status",
            "price_agreed",
            "payment_status",
            "created_at",
            "updated_at",
            "status_history",
        ]


class OrderCreateSerializer(serializers.ModelSerializer):
    profession_id = serializers.PrimaryKeyRelatedField(
        queryset=Profession.objects.filter(is_active=True), source="profession"
    )
    region_id = serializers.PrimaryKeyRelatedField(
        queryset=Region.objects.all(), source="region"
    )
    city_id = serializers.PrimaryKeyRelatedField(
        queryset=City.objects.all(), source="city"
    )

    class Meta:
        model = Order
        fields = [
            "profession_id",
            "region_id",
            "city_id",
            "address_text",
            "description",
            "scheduled_at",
        ]

    def validate(self, attrs):
        region = attrs.get("region")
        city = attrs.get("city")
        if city and region and city.region_id != region.id:
            raise serializers.ValidationError("City does not belong to selected region.")
        return attrs


class OrderAcceptSerializer(serializers.Serializer):
    price_agreed = serializers.DecimalField(
        max_digits=12, decimal_places=2, required=False, allow_null=True, min_value=0
    )
