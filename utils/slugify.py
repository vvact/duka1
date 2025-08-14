import re
from django.utils.text import slugify

def generate_unique_slug(instance, value, slug_field_name='slug', queryset=None, slug_separator='-'):
    """
    Generates a unique slug for a Django model instance.

    Args:
        instance: The model instance for which to generate the slug.
        value: The string to slugify (usually the name/title).
        slug_field_name: The field name on the model to store slug (default 'slug').
        queryset: Optional queryset to check uniqueness against. Defaults to instance's model objects.
        slug_separator: Separator to use in slug (default '-').
    
    Returns:
        A unique slug string.
    """
    slug = slugify(value)
    if not queryset:
        queryset = instance.__class__.objects.all()
    
    unique_slug = slug
    index = 1

    # Build a filter to exclude the current instance when editing
    filter_kwargs = {slug_field_name: unique_slug}
    if instance.pk:
        queryset = queryset.exclude(pk=instance.pk)
    
    while queryset.filter(**filter_kwargs).exists():
        unique_slug = f"{slug}{slug_separator}{index}"
        filter_kwargs[slug_field_name] = unique_slug
        index += 1
    
    return unique_slug
