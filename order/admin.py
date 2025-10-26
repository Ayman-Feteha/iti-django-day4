from django.contrib import admin
from .models import Order

# Register your models here.

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['pk', 'user_name', 'product', 'product_quantity', 'total_price', 'status', 'created_at']
    list_filter = ['status', 'created_at', 'product']
    search_fields = ['user_name', 'email', 'product__name']
    list_editable = ['status']
    readonly_fields = ['created_at', 'updated_at', 'total_price']
    
    fieldsets = (
        ('Customer Information', {
            'fields': ('user_name', 'email', 'address')
        }),
        ('Order Details', {
            'fields': ('product', 'product_quantity', 'status')
        }),
        ('Summary', {
            'fields': ('total_price',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def total_price(self, obj):
        return f"${obj.total_price}"
    total_price.short_description = 'Total Price'
