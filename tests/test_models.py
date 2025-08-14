import pytest
from products.models import Category, Product, Variant
from decimal import Decimal

@pytest.mark.django_db
def test_category_creation():
    category = Category.objects.create(name="Electronics")
    assert category.name == "Electronics"
    assert category.slug == "electronics"
    assert category.is_active is True

@pytest.mark.django_db
def test_product_creation_and_relationship():
    category = Category.objects.create(name="Clothing")
    product = Product.objects.create(
        category=category,
        name="T-shirt",
        base_price=Decimal("1500.00"),
        discount_price=Decimal("1200.00"),
        has_variants=True,
        stock=0,  # stock ignored when has_variants=True
    )
    assert product.category == category
    assert product.name == "T-shirt"
    assert product.slug == "t-shirt"
    assert product.base_price == Decimal("1500.00")
    assert product.discount_price == Decimal("1200.00")
    assert product.has_variants is True
    assert product.stock == 0
    assert product.is_active is True

@pytest.mark.django_db
def test_variant_creation_and_str_method():
    category = Category.objects.create(name="Clothing")
    product = Product.objects.create(
        category=category,
        name="Sneakers",
        base_price=Decimal("3000.00"),
        has_variants=True,
        stock=0,
    )
    variant = Variant.objects.create(
        product=product,
        sku="SNK-123",
        name="Size 9, Blue",
        price=Decimal("3200.00"),
        stock=5,
        is_active=True,
    )
    assert variant.product == product
    assert variant.sku == "SNK-123"
    assert variant.name == "Size 9, Blue"
    assert variant.price == Decimal("3200.00")
    assert variant.stock == 5
    assert variant.is_active is True
    assert str(variant) == f"{product.name} - {variant.name}"
