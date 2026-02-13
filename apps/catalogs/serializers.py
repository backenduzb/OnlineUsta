from rest_framework import serializers

from .models import Profession


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = ["id", "name", "icon", "is_active"]
        read_only_fields = ["id"]
