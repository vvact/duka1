# utils/sku_generator.py
import re

def generate_short_sku(instance):
    if hasattr(instance, 'name'):  
        # For Product
        base_name = instance.name
    elif hasattr(instance, 'product') and hasattr(instance.product, 'name'):  
        # For Variant
        base_name = instance.product.name
        if instance.size:
            base_name += f"-{instance.size}"
        if instance.color:
            base_name += f"-{instance.color}"
    else:
        base_name = "ITEM"

    # Remove non-alphanumeric and take first 3 letters of each word
    cleaned = re.sub(r'[^A-Za-z0-9 ]+', '', base_name)
    short_code = "".join(word[:3].upper() for word in cleaned.split() if word)

    return short_code or "SKU"
