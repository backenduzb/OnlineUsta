from django.contrib import admin

from .models import Message, Room


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ["id", "order", "created_at"]
    search_fields = ["order__id"]


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ["id", "room", "sender", "created_at", "is_read"]
    search_fields = ["room__order__id", "sender__username", "sender__full_name"]
    list_filter = ["is_read"]
