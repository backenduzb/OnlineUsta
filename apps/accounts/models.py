from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import Q


class UserType(models.TextChoices):
    CLIENT = "CLIENT", "Client"
    MASTER = "MASTER", "Master"


class User(AbstractUser):
    full_name = models.CharField(max_length=512, blank=True)
    user_type = models.CharField(
        max_length=16, choices=UserType.choices, default=UserType.CLIENT
    )
    phone = models.CharField(max_length=32, null=True, blank=True)
    region = models.ForeignKey(
        "regions.Region", on_delete=models.SET_NULL, null=True, blank=True
    )
    city = models.ForeignKey("regions.City", on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.full_name or self.username

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["phone"],
                condition=Q(phone__isnull=False) & ~Q(phone=""),
                name="unique_non_empty_phone",
            )
        ]


class MasterProfile(models.Model):
    user = models.OneToOneField(
        "accounts.User", on_delete=models.CASCADE, related_name="master_profile"
    )
    profession = models.ForeignKey(
        "catalogs.Profession", on_delete=models.PROTECT, related_name="masters"
    )
    bio = models.TextField(blank=True)
    base_price = models.DecimalField(max_digits=12, decimal_places=2)
    experience_years = models.PositiveIntegerField(default=0)
    rating_avg = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    rating_count = models.PositiveIntegerField(default=0)
    is_verified = models.BooleanField(default=False)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    def __str__(self):
        return f"{self.user} - {self.profession}"
