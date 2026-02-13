from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import MasterProfile, User


@admin.register(User)
class UserRegister(UserAdmin):
    list_display = ["username", "full_name", "user_type", "phone", "is_staff"]
    search_fields = ["username", "full_name", "phone"]
    fieldsets = UserAdmin.fieldsets + (
        ("Profile", {"fields": ("full_name", "user_type", "phone", "region", "city")}),
    )


@admin.register(MasterProfile)
class MasterProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "profession", "base_price", "rating_avg", "is_verified"]
    search_fields = ["user__username", "user__full_name"]
    list_filter = ["is_verified", "profession"]
