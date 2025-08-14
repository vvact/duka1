import pytest
from products.models import Category, Product
from utils.slugify import generate_unique_slug

@pytest.mark.django_db
def test_category_slug_auto_generation():
    category = Category.objects.create(name='Test Category')
    # Slug should be auto-generated or you can call generate_unique_slug explicitly
    assert category.slug == 'test-category'

@pytest.mark.django_db
def test_product_slug_auto_generation():
    category = Category.objects.create(name='Test Category')
    product = Product.objects.create(
        category=category,
        name='Test Product',
        base_price=1000.00,
        stock=10
    )
    assert product.slug == 'test-product'

@pytest.mark.django_db
def test_generate_unique_slug_creates_unique_slug():
    category1 = Category.objects.create(name='Test Category', slug='test-category')
    # Create another category with same name to trigger unique slug generation
    category2 = Category(name='Test Category')
    slug = generate_unique_slug(category2, category2.name)
    assert slug == 'test-category-1'

@pytest.mark.django_db
def test_generate_unique_slug_excludes_instance_pk():
    category = Category.objects.create(name='Unique Category')
    # Updating the same instance should not add suffix
    slug = generate_unique_slug(category, category.name)
    assert slug == category.slug
