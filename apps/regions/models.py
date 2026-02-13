from django.db import models


class Region(models.Model):
    name = models.CharField(max_length=64, unique=True)

    def __str__(self):
        return str(self.name)

    class Meta:
        verbose_name = "Region"
        verbose_name_plural = "Regions"


class City(models.Model):
    name = models.CharField(max_length=128)
    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name="cities")

    def __str__(self):
        return str(self.name)

    class Meta:
        verbose_name = "City"
        verbose_name_plural = "Cities"
        constraints = [
            models.UniqueConstraint(
                fields=["region", "name"], name="unique_city_per_region"
            )
        ]
