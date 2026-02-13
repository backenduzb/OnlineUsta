from django.db import models

class Region(models.Model):
    name = models.CharField(max_length=64)

    def __str__(self):
        return str(self.name)

    class Meta:
        verbose_name = "Viloyat"
        verbose_name_plural = "Viloyatlar"


class City(models.Model):
    name = models.CharField(max_length=128)
    region = models.ForeignKey(Region, on_delete=models.CASCADE)

    def __str__(self):
        return str(self.name)

    class Meta:
        verbose_name = "Tuman"
        verbose_name_plural = "Tumanlar"
