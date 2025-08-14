from django.db import models
from utils.sku_generator import generate_short_sku
from django.core.exceptions import ValidationError

from django.db import models
from django.utils import timezone
from datetime import timedelta


class Color(models.Model):
    name = models.CharField(max_length=50, db_index=True)
    hex_code = models.CharField(max_length=7, blank=True, null=True)

    def __str__(self):
        return self.name


class Size(models.Model):
    name = models.CharField(max_length=50, db_index=True)

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(max_length=255, db_index=True)
    slug = models.SlugField(unique=True, blank=True, db_index=True)
    image = models.ImageField(upload_to='categories/', blank=True, null=True)  # New field

    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products', db_index=True)
    name = models.CharField(max_length=255, db_index=True)
    slug = models.SlugField(unique=True, blank=True, db_index=True)
    description = models.TextField(blank=True)
    base_price = models.DecimalField(max_digits=12, decimal_places=2)
    discount_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    has_variants = models.BooleanField(default=False, db_index=True)
    stock = models.PositiveIntegerField(default=0)  # Used if no variants
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    
    def get_final_price(self):
        return self.discount_price if self.discount_price is not None else self.base_price

    def is_new_arrival(self):
        # Define new arrival as added within the last 30 days (adjust as needed)
        return self.created_at >= timezone.now() - timedelta(days=30)
    class Meta:
        verbose_name_plural = "Products"
        ordering = ['name']

    def __str__(self):
        return self.name


class Variant(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants', db_index=True)
    sku = models.CharField(max_length=100, unique=True, blank=True, db_index=True)
    color = models.ForeignKey(Color, on_delete=models.SET_NULL, null=True, blank=True, db_index=True)
    size = models.ForeignKey(Size, on_delete=models.SET_NULL, null=True, blank=True, db_index=True)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        verbose_name_plural = "Variants"
        ordering = ['product', 'size', 'color']
        indexes = [
            models.Index(fields=['product', 'color', 'size']),
        ]

    def __str__(self):
        parts = []
        if self.size:
            parts.append(f"Size {self.size}")
        if self.color:
            parts.append(f"Color {self.color}")
        desc = ", ".join(parts) if parts else self.sku
        return f"{self.product.name} - {desc}"

    def save(self, *args, **kwargs):
        if not self.sku:
            base_sku = generate_short_sku(self)
            sku = base_sku
            counter = 1
            while Variant.objects.filter(sku=sku).exists():
                sku = f"{base_sku}{counter}"
                counter += 1
            self.sku = sku
        super().save(*args, **kwargs)


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images', db_index=True)
    image = models.ImageField(upload_to='product_images/')
    alt_text = models.CharField(max_length=255, blank=True)
    is_featured = models.BooleanField(default=False, db_index=True)  # main image flag
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        verbose_name_plural = "Product Images"
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if self.is_featured:
            # Unset other featured images for this product
            ProductImage.objects.filter(product=self.product, is_featured=True).exclude(pk=self.pk).update(is_featured=False)
        super().save(*args, **kwargs)

    def clean(self):
        if not self.is_featured:
            count = ProductImage.objects.filter(product=self.product, is_featured=False).exclude(pk=self.pk).count()
            if count >= 4:
                raise ValidationError("You can only have 4 gallery images per product.")

    def __str__(self):
        return f"Image for {self.product.name}"


from django.core.exceptions import ValidationError
from django.utils.html import format_html

class VariantImage(models.Model):
    variant = models.OneToOneField('Variant', on_delete=models.CASCADE, related_name='image', db_index=True)
    image = models.ImageField(upload_to='variant_images/')
    alt_text = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        verbose_name_plural = "Variant Images"
        ordering = ['-created_at']

    def clean(self):
        if VariantImage.objects.filter(variant=self.variant).exclude(pk=self.pk).exists():
            raise ValidationError("A variant can only have one image.")

    def image_tag(self):
        """Show preview in admin."""
        if self.image:
            return format_html('<img src="{}" width="60" height="60" style="object-fit:cover;"/>', self.image.url)
        return ""
    image_tag.short_description = "Preview"

    def __str__(self):
        return f"Image for {self.variant}"


import uuid

class InstagramPhoto(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    image = models.ImageField(upload_to='instagram_photos/')  # store uploaded images
    caption = models.TextField(blank=True, null=True)
    permalink = models.URLField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Photo {self.id}"
