from django.db import models

class Profession(models.Model):
    name = models.CharField(max_length=512)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    
    def __str__(self):
        return str(self.name)
        
    class Meta:
        verbose_name = "Usta"
        verbose_name_plural = "Ustalar"