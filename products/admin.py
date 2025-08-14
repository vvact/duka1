from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Product, Variant, Color, Size, ProductImage, VariantImage

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'is_active')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}
    list_filter = ('is_active',)

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ('image', 'image_preview', 'alt_text', 'is_featured')
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height: 100px; max-width: 100px;" />', obj.image.url
            )
        return "-"
    image_preview.short_description = 'Preview'

class VariantInline(admin.TabularInline):
    model = Variant
    extra = 1
    fields = ('sku', 'color', 'size', 'price', 'stock', 'is_active')
    readonly_fields = ('sku',)

class VariantImageInline(admin.StackedInline):
    model = VariantImage
    extra = 0
    max_num = 1  # limit to one image per variant
    fields = ('image_preview', 'image', 'alt_text')
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height: 100px; max-width: 100px;" />', obj.image.url
            )
        return "-"
    image_preview.short_description = 'Preview'

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'category', 'base_price', 'discount_price', 'has_variants', 'stock', 'is_active'
    )
    search_fields = ('name', 'category__name')
    list_filter = ('is_active', 'category', 'has_variants')
    prepopulated_fields = {'slug': ('name',)}

    inlines = [VariantInline, ProductImageInline]

@admin.register(Variant)
class VariantAdmin(admin.ModelAdmin):
    list_display = ('sku', 'product', 'color', 'size', 'price', 'stock', 'is_active')
    search_fields = ('sku', 'product__name', 'color__name', 'size__name')
    list_filter = ('is_active', 'color', 'size')
    readonly_fields = ('sku',)

    inlines = [VariantImageInline]

@admin.register(Color)
class ColorAdmin(admin.ModelAdmin):
    list_display = ('name', 'hex_code')
    search_fields = ('name',)

@admin.register(Size)
class SizeAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


from django.contrib import admin
from .models import InstagramPhoto

admin.site.register(InstagramPhoto)
