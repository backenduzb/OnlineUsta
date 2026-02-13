from django.contrib import admin

from .models import Transaction


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ["id", "order", "provider", "amount", "status", "provider_txn_id"]
    search_fields = ["provider_txn_id", "order__id"]
    list_filter = ["provider", "status"]
