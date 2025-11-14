from django.contrib import admin
from .models import InventoryItem


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ['sku', 'name', 'quantity_in_stock', 'stock_status', 'unit_cost', 'selling_price']
    list_filter = ['category', 'created_at']
    search_fields = ['sku', 'name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    def stock_status(self, obj):
        return obj.stock_status
    stock_status.short_description = 'Stock Status'
