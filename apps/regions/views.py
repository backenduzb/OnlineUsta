from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny

from .models import City, Region
from .serializers import CitySerializer, RegionSerializer


class RegionListView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = RegionSerializer

    def get_queryset(self):
        return Region.objects.all().order_by("name")


class CityListView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = CitySerializer

    def get_queryset(self):
        return City.objects.filter(region_id=self.kwargs["region_id"]).order_by("name")
