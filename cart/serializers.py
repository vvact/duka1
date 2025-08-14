from rest_framework import serializers
from .models import Cart, CartItem
from products.models import Product, Variant  # Make sure these names match your models
from products.serializers import ProductListSerializer


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductListSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(), source='product', write_only=True
    )
    variant_id = serializers.PrimaryKeyRelatedField(
        queryset=Variant.objects.all(),
        source='variant',
        write_only=True,
        required=False,
        allow_null=True,
    )
    total_price = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = [
            'id',
            'product',
            'product_id',
            'variant',
            'variant_id',
            'quantity',
            'total_price',
        ]
        read_only_fields = ['id', 'product', 'variant', 'total_price']

    def get_total_price(self, obj):
        return obj.total_price

    def validate(self, data):
        product = data.get('product')
        variant = data.get('variant', None)
        quantity = data.get('quantity', 1)

        if product is None:
            raise serializers.ValidationError("Product must be provided.")

        # If product has variants, and variant is missing, optionally enforce variant presence
        if product.has_variants and variant is None:
            raise serializers.ValidationError("Variant must be provided for products with variants.")

        # Get stock safely
        stock = variant.stock if variant else product.stock

        if quantity > stock:
            raise serializers.ValidationError(
                f"Requested quantity ({quantity}) exceeds available stock ({stock})."
            )
        return data

    def create(self, validated_data):
        cart = self.context['cart']
        product = validated_data['product']
        variant = validated_data.get('variant')
        quantity = validated_data.get('quantity', 1)

        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            variant=variant,
            defaults={'quantity': quantity}
        )
        if not created:
            new_quantity = item.quantity + quantity
            # Validate new quantity against stock
            stock = variant.stock if variant else product.stock
            if new_quantity > stock:
                raise serializers.ValidationError(
                    f"Total quantity ({new_quantity}) exceeds available stock ({stock})."
                )
            item.quantity = new_quantity
            item.save()
        return item

    def update(self, instance, validated_data):
        quantity = validated_data.get('quantity', instance.quantity)
        stock = instance.variant.stock if instance.variant else instance.product.stock

        if quantity > stock:
            raise serializers.ValidationError(
                f"Requested quantity ({quantity}) exceeds available stock ({stock})."
            )

        instance.quantity = quantity
        instance.save()
        return instance


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_price = serializers.SerializerMethodField()
    total_items = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = [
            'id',
            'user',
            'session_key',
            'created_at',
            'items',
            'total_price',
            'total_items',
        ]
        read_only_fields = [
            'id',
            'user',
            'session_key',
            'created_at',
            'items',
            'total_price',
            'total_items',
        ]

    def get_total_price(self, obj):
        # Returns total price formatted as string with 2 decimal places
        return f"{obj.total_price():.2f}"

    def get_total_items(self, obj):
        # Returns total quantity of items in cart
        return obj.total_items()
