from rest_framework import serializers
from .models import (
    Category, Product, Variant, Color, Size,
    ProductImage, VariantImage, InstagramPhoto
)

# --- Basic related serializers ---

class ColorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Color
        fields = ['id', 'name', 'hex_code']

class SizeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Size
        fields = ['id', 'name']

class CategorySerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'name', 'image', 'slug', 'product_count']

class ProductImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ProductImage
        fields = ['id', 'image_url', 'alt_text', 'is_featured']

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None

class VariantImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = VariantImage
        fields = ['id', 'image_url', 'alt_text']
        read_only_fields = ['image_url']

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None

class VariantSerializer(serializers.ModelSerializer):
    color = ColorSerializer()
    size = SizeSerializer()
    image = VariantImageSerializer(read_only=True)
    in_stock = serializers.SerializerMethodField()

    class Meta:
        model = Variant
        fields = [
            'id', 'sku', 'color', 'size', 'price', 'stock',
            'is_active', 'image', 'in_stock'
        ]

    def get_in_stock(self, obj):
        return obj.stock > 0

# --- Main Product serializers ---

class BaseProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug',
            'base_price', 'discount_price',
        ]

class ProductListSerializer(BaseProductSerializer):
    featured_image = serializers.SerializerMethodField()

    class Meta(BaseProductSerializer.Meta):
        model = Product
        fields = BaseProductSerializer.Meta.fields + ['featured_image']

    def get_featured_image(self, obj):
        request = self.context.get('request')
        url = None
        if hasattr(obj, 'featured_images') and obj.featured_images:
            url = obj.featured_images[0].image.url
        elif hasattr(obj, 'images') and obj.images.all():
            url = obj.images.all()[0].image.url

        if url and request:
            return request.build_absolute_uri(url)
        return url

class ProductDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer()
    images = serializers.SerializerMethodField()
    variants = VariantSerializer(many=True)
    active_price = serializers.SerializerMethodField()
    in_stock = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'description',
            'base_price', 'discount_price', 'active_price',
            'has_variants', 'stock', 'in_stock',
            'is_active', 'category', 'images', 'variants'
        ]

    def get_images(self, obj):
        images = obj.images.all().order_by('-is_featured', 'id')
        return ProductImageSerializer(images, many=True, context=self.context).data

    def get_active_price(self, obj):
        return obj.discount_price if obj.discount_price else obj.base_price

    def get_in_stock(self, obj):
        if obj.has_variants:
            return any(v.stock > 0 for v in obj.variants.all())
        return obj.stock > 0

class InstagramPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = InstagramPhoto
        fields = ['id', 'image', 'caption', 'permalink', 'timestamp']
