from django.contrib import admin
from .models import Cart, CartItem

class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "session_key", "created_at", "total_items", "total_price_display")
    search_fields = ("session_key", "user__username")
    list_filter = ("created_at",)
    inlines = [CartItemInline]

    def total_items(self, obj):
        return obj.items.count()

    def total_price_display(self, obj):
        return obj.total_price  # directly from DB
    total_price_display.short_description = "Total Price"

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ("id", "cart", "product", "variant", "quantity")
    search_fields = ("product__name", "cart__session_key")
    list_filter = ("product",)
