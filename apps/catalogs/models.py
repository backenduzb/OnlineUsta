from django.db import models


class Profession(models.Model):
    name = models.CharField(max_length=128, unique=True)
    is_active = models.BooleanField(default=True)
    icon = models.URLField(blank=True)

    def __str__(self):
        return str(self.name)

    class Meta:
        verbose_name = "Profession"
        verbose_name_plural = "Professions"
