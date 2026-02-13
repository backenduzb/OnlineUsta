from django.contrib import admin
from .models import User

@admin.register(User)
class UserRegister(admin.ModelAdmin):
    list_display = ['username', 'full_name', 'profession', 'is_client']
    search_fields = ['username', 'full_name']