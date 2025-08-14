from django.db.models.signals import pre_save, post_save, post_delete
from django.dispatch import receiver
from django.core.cache import cache
from .models import Category, Product
from utils.slugify import generate_unique_slug

CATEGORY_LIST_CACHE_KEY = "category_list_cache"

@receiver(pre_save, sender=Category)
def category_pre_save(sender, instance, **kwargs):
    """
    Generate or update slug before saving Category,
    especially if name changes.
    """
    new_slug = generate_unique_slug(instance, instance.name)
    if instance.slug != new_slug:
        instance.slug = new_slug

@receiver(pre_save, sender=Product)
def product_pre_save(sender, instance, **kwargs):
    """
    Generate or update slug before saving Product,
    especially if name changes.
    """
    new_slug = generate_unique_slug(instance, instance.name)
    if instance.slug != new_slug:
        instance.slug = new_slug

def invalidate_category_cache():
    """
    Clear cached category-related data.
    Uses delete_pattern if supported (e.g. Redis).
    Otherwise, falls back to clearing entire cache (use with care).
    """
    if hasattr(cache, 'delete_pattern'):
        cache.delete_pattern("*api/products/categories/*")
    else:
        # Warning: this clears the entire cache, consider your use case carefully
        cache.clear()

@receiver([post_save, post_delete], sender=Category)
def clear_category_cache(sender, **kwargs):
    """
    Invalidate category cache when Category is saved or deleted.
    """
    invalidate_category_cache()

@receiver([post_save, post_delete], sender=Product)
def clear_category_list_cache(sender, **kwargs):
    """
    Invalidate category cache when Product is saved or deleted,
    because product changes may affect category product counts.
    """
    invalidate_category_cache()

@receiver([post_save, post_delete], sender=Product)
def invalidate_related_products_cache(sender, instance, **kwargs):
    """
    Invalidate related products cache for the category of the changed product.
    """
    if hasattr(instance, 'category') and instance.category and instance.category.pk:
        category_id = instance.category.id
        cache_key = f"related_products_category_{category_id}"
        cache.delete(cache_key)
