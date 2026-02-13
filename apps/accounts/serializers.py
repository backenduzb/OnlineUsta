from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers

from apps.catalogs.models import Profession
from apps.catalogs.serializers import ProfessionSerializer
from apps.regions.models import City, Region
from apps.regions.serializers import CitySerializer, RegionSerializer

from .models import MasterProfile, UserType

User = get_user_model()


class MasterProfileSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)
    profession_id = serializers.PrimaryKeyRelatedField(
        queryset=Profession.objects.filter(is_active=True),
        source="profession",
        write_only=True,
        required=False,
    )

    class Meta:
        model = MasterProfile
        fields = [
            "profession",
            "profession_id",
            "bio",
            "base_price",
            "experience_years",
            "rating_avg",
            "rating_count",
            "is_verified",
            "latitude",
            "longitude",
        ]
        read_only_fields = ["rating_avg", "rating_count", "is_verified"]


class UserSerializer(serializers.ModelSerializer):
    region = RegionSerializer(read_only=True)
    city = CitySerializer(read_only=True)
    region_id = serializers.PrimaryKeyRelatedField(
        queryset=Region.objects.all(), source="region", write_only=True, required=False
    )
    city_id = serializers.PrimaryKeyRelatedField(
        queryset=City.objects.all(), source="city", write_only=True, required=False
    )
    master_profile = MasterProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "full_name",
            "user_type",
            "phone",
            "region",
            "city",
            "region_id",
            "city_id",
            "master_profile",
        ]
        read_only_fields = ["id", "username", "user_type"]

    def validate(self, attrs):
        region = attrs.get("region") or getattr(self.instance, "region", None)
        city = attrs.get("city") or getattr(self.instance, "city", None)
        if city and region and city.region_id != region.id:
            raise serializers.ValidationError("City does not belong to selected region.")

        phone = attrs.get("phone")
        if phone and User.objects.filter(phone=phone).exclude(id=getattr(self.instance, "id", None)).exists():
            raise serializers.ValidationError({"phone": "Phone already exists."})
        return attrs


class MeSerializer(UserSerializer):
    master_profile = MasterProfileSerializer(required=False)

    def update(self, instance, validated_data):
        master_data = validated_data.pop("master_profile", None)
        instance = super().update(instance, validated_data)

        if master_data is not None and instance.user_type == UserType.MASTER:
            profile, _ = MasterProfile.objects.get_or_create(user=instance)
            for field, value in master_data.items():
                setattr(profile, field, value)
            profile.save()
        return instance


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, min_length=6)
    email = serializers.EmailField(required=False, allow_blank=True)
    full_name = serializers.CharField(required=False, allow_blank=True)
    phone = serializers.CharField(required=False, allow_blank=True)
    user_type = serializers.ChoiceField(choices=UserType.choices)
    region_id = serializers.PrimaryKeyRelatedField(
        queryset=Region.objects.all(), source="region", required=False, allow_null=True
    )
    city_id = serializers.PrimaryKeyRelatedField(
        queryset=City.objects.all(), source="city", required=False, allow_null=True
    )
    profession_id = serializers.PrimaryKeyRelatedField(
        queryset=Profession.objects.filter(is_active=True),
        source="profession",
        required=False,
        allow_null=True,
    )
    base_price = serializers.DecimalField(
        max_digits=12, decimal_places=2, required=False, allow_null=True, min_value=0
    )
    experience_years = serializers.IntegerField(required=False, allow_null=True, min_value=0)
    bio = serializers.CharField(required=False, allow_blank=True)

    def validate(self, attrs):
        user_type = attrs.get("user_type")
        username = attrs.get("username")
        phone = attrs.get("phone")
        profession = attrs.get("profession")
        base_price = attrs.get("base_price")
        experience_years = attrs.get("experience_years")
        region = attrs.get("region")
        city = attrs.get("city")

        if username and User.objects.filter(username=username).exists():
            raise serializers.ValidationError({"username": "Username already exists."})
        if phone and User.objects.filter(phone=phone).exists():
            raise serializers.ValidationError({"phone": "Phone already exists."})

        if city and region and city.region_id != region.id:
            raise serializers.ValidationError("City does not belong to selected region.")

        if user_type == UserType.MASTER:
            missing = []
            if profession is None:
                missing.append("profession_id")
            if base_price is None:
                missing.append("base_price")
            if experience_years is None:
                missing.append("experience_years")
            if missing:
                raise serializers.ValidationError(
                    {"detail": f"Missing fields for master: {', '.join(missing)}"}
                )
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        profession = validated_data.pop("profession", None)
        base_price = validated_data.pop("base_price", None)
        experience_years = validated_data.pop("experience_years", None)
        bio = validated_data.pop("bio", "")
        password = validated_data.pop("password")

        user = User(**validated_data)
        user.set_password(password)
        user.save()

        if user.user_type == UserType.MASTER:
            MasterProfile.objects.create(
                user=user,
                profession=profession,
                base_price=base_price,
                experience_years=experience_years,
                bio=bio,
            )
        return user

    def to_representation(self, instance):
        return UserSerializer(instance).data


class MasterPublicSerializer(serializers.ModelSerializer):
    region = RegionSerializer(read_only=True)
    city = CitySerializer(read_only=True)
    master_profile = MasterProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "full_name",
            "username",
            "phone",
            "region",
            "city",
            "master_profile",
        ]
