from django.contrib import admin
from .models import Profession

@admin.register(Profession)
class ProfessionRegister(admin.ModelAdmin):
    list_display = ['name', 'price']
    search_fields = ['name']
    