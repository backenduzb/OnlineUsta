from django.contrib import admin

from .models import Order, OrderStatusHistory


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["id", "client", "master", "profession", "status", "created_at"]
    list_filter = ["status", "profession", "region"]
    search_fields = ["id", "client__username", "master__username"]


@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ["order", "old_status", "new_status", "changed_by", "created_at"]
    list_filter = ["old_status", "new_status"]
