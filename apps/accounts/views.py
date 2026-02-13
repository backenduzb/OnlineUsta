from django.contrib.auth import get_user_model
from rest_framework.generics import CreateAPIView, ListAPIView, RetrieveAPIView, RetrieveUpdateAPIView
from rest_framework.permissions import AllowAny

from .models import UserType
from .serializers import MasterPublicSerializer, MeSerializer, RegisterSerializer

User = get_user_model()


class RegisterView(CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer


class MeView(RetrieveUpdateAPIView):
    serializer_class = MeSerializer

    def get_object(self):
        return self.request.user


class MasterListView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = MasterPublicSerializer

    def get_queryset(self):
        qs = (
            User.objects.filter(user_type=UserType.MASTER, master_profile__isnull=False)
            .select_related("region", "city", "master_profile__profession")
            .order_by("-master_profile__rating_avg")
        )

        params = self.request.query_params
        profession = params.get("profession")
        region = params.get("region")
        city = params.get("city")
        min_price = params.get("min_price")
        max_price = params.get("max_price")
        ordering = params.get("ordering")

        if profession:
            qs = qs.filter(master_profile__profession_id=profession)
        if region:
            qs = qs.filter(region_id=region)
        if city:
            qs = qs.filter(city_id=city)
        if min_price:
            qs = qs.filter(master_profile__base_price__gte=min_price)
        if max_price:
            qs = qs.filter(master_profile__base_price__lte=max_price)

        ordering_map = {
            "rating": "master_profile__rating_avg",
            "-rating": "-master_profile__rating_avg",
            "price": "master_profile__base_price",
            "-price": "-master_profile__base_price",
        }
        if ordering in ordering_map:
            qs = qs.order_by(ordering_map[ordering])
        return qs


class MasterDetailView(RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = MasterPublicSerializer

    def get_queryset(self):
        return (
            User.objects.filter(user_type=UserType.MASTER, master_profile__isnull=False)
            .select_related("region", "city", "master_profile__profession")
            .order_by("-master_profile__rating_avg")
        )
