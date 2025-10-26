from django.contrib import admin
from .models import Product

# Register your models here.

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'quantity', 'is_available', 'created_at']
    list_filter = ['created_at', 'updated_at']
    search_fields = ['name']
    list_editable = ['price', 'quantity']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Product Information', {
            'fields': ('name', 'price', 'image', 'quantity')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def is_available(self, obj):
        return obj.quantity > 0
    is_available.boolean = True
    is_available.short_description = 'Available'
