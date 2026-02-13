from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny

from .models import Profession
from .serializers import ProfessionSerializer


class ProfessionListView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = ProfessionSerializer

    def get_queryset(self):
        return Profession.objects.filter(is_active=True).order_by("name")
