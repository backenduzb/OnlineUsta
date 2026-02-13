from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    full_name = models.CharField(max_length=512, blank=True)
    is_client = models.BooleanField(default=True)

    profession = models.ForeignKey(
        "catalogs.Profession", on_delete=models.SET_NULL, null=True, blank=True
    )
    region = models.ForeignKey(
        "regions.Region", on_delete=models.SET_NULL, null=True, blank=True
    )
    city = models.ForeignKey(
        "regions.City", on_delete=models.SET_NULL, null=True, blank=True
    )
    
    def __str__(self):
        return self.full_name or self.username

