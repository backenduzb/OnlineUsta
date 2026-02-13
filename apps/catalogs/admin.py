from django.contrib import admin

from .models import Profession


@admin.register(Profession)
class ProfessionRegister(admin.ModelAdmin):
    list_display = ["name", "is_active"]
    search_fields = ["name"]
    list_filter = ["is_active"]
