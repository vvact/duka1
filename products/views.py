from django.db.models import Prefetch, Count, Q
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.core.cache import cache
from django.utils import timezone
from datetime import timedelta

from rest_framework import generics
from rest_framework.response import Response

from .models import Product, ProductImage, Category, InstagramPhoto
from .serializers import (
    CategorySerializer,
    ProductListSerializer,
    ProductDetailSerializer,
    InstagramPhotoSerializer,
)

CACHE_TIMEOUT = 60 * 5  # 5 minutes cache expiration


class ProductListView(generics.ListAPIView):
    """
    Paginated list of products with optional filtering by featured and new arrivals.
    """
    serializer_class = ProductListSerializer

    def get_queryset(self):
        queryset = (
            Product.objects.filter(is_active=True)
            .select_related('category')
            .prefetch_related(
                Prefetch(
                    'images',
                    queryset=ProductImage.objects.filter(is_featured=True).order_by('-is_featured'),
                    to_attr='featured_images'
                )
            )
            .only(
                'id', 'name', 'slug', 'base_price', 'discount_price', 'is_active',
                'category__id', 'category__name', 'category__slug'
            )
            .order_by('-id')
        )

        featured = self.request.query_params.get('featured')
        new_arrivals = self.request.query_params.get('new_arrivals')

        if featured is not None:
            if featured.lower() == 'true':
                queryset = queryset.filter(is_featured=True)
            elif featured.lower() == 'false':
                queryset = queryset.filter(is_featured=False)

        if new_arrivals is not None:
            last_30_days = timezone.now() - timedelta(days=30)
            if new_arrivals.lower() == 'true':
                queryset = queryset.filter(created_at__gte=last_30_days)
            elif new_arrivals.lower() == 'false':
                queryset = queryset.exclude(created_at__gte=last_30_days)

        return queryset


@method_decorator(cache_page(60 * 5), name='dispatch')
class ProductDetailView(generics.RetrieveAPIView):
    """
    Retrieve product detail by slug including related products.
    """
    serializer_class = ProductDetailSerializer
    lookup_field = "slug"

    def get_queryset(self):
        return (
            Product.objects
            .select_related('category')
            .prefetch_related(
                'images',
                'variants__color',
                'variants__size',
                'variants__image',
            )
        )

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)

        related_products = (
            Product.objects.filter(is_active=True, category=instance.category)
            .exclude(id=instance.id)
            .select_related('category')
            .prefetch_related(
                Prefetch(
                    'images',
                    queryset=ProductImage.objects.filter(is_featured=True),
                    to_attr='featured_images'
                )
            )[:4]
        )
        related_serializer = ProductListSerializer(
            related_products, many=True, context={'request': request}
        )

        return Response({
            "product": serializer.data,
            "related_products": related_serializer.data,
        })


@method_decorator(cache_page(60 * 10, key_prefix="category_list_cache"), name='dispatch')
class CategoryListView(generics.ListAPIView):
    """
    Returns all active categories with product counts.
    """
    serializer_class = CategorySerializer

    def get_queryset(self):
        return (
            Category.objects
            .annotate(product_count=Count('products', filter=Q(products__is_active=True)))
            .filter(product_count__gt=0)
            .order_by('name')
        )


class CategoryProductsView(generics.ListAPIView):
    """
    Returns products by category slug with pagination and category metadata.
    """
    serializer_class = ProductListSerializer

    def get_queryset(self):
        category_slug = self.kwargs['slug']
        ordering = self.request.query_params.get('ordering', '-id')  # default newest first
        return (
            Product.objects.filter(is_active=True, category__slug=category_slug)
            .select_related('category')
            .prefetch_related('images')
            .order_by(ordering)
        )

    def list(self, request, *args, **kwargs):
        category_slug = self.kwargs['slug']
        category = get_object_or_404(Category, slug=category_slug)
        queryset = self.get_queryset()
        product_count = queryset.count()

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            paginated_response = self.get_paginated_response(serializer.data)
            paginated_response.data.update({
                "category": {
                    "id": category.id,
                    "name": category.name,
                    "slug": category.slug,
                },
                "product_count": product_count,
            })
            return paginated_response

        serializer = self.get_serializer(queryset, many=True)
        return Response({
            "category": {
                "id": category.id,
                "name": category.name,
                "slug": category.slug,
            },
            "product_count": product_count,
            "products": serializer.data,
        })


class RelatedProductsView(generics.ListAPIView):
    """
    Returns related products for a product, cached for performance.
    """
    serializer_class = ProductListSerializer

    def get_queryset(self):
        product_slug = self.kwargs['slug']
        product = Product.objects.select_related('category').filter(slug=product_slug).first()
        if not product:
            return Product.objects.none()

        cache_key = f"related_products_{product.slug}"
        related_products = cache.get(cache_key)
        if related_products is None:
            related_products = (
                Product.objects.filter(is_active=True, category=product.category)
                .exclude(id=product.id)
                .select_related('category')
                .prefetch_related('images')
                .order_by('-id')[:10]
            )
            cache.set(cache_key, related_products, CACHE_TIMEOUT)
        return related_products

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


@method_decorator(cache_page(60 * 5), name='dispatch')
class InstagramPhotoListCreateAPIView(generics.ListCreateAPIView):
    queryset = InstagramPhoto.objects.order_by('-timestamp')
    serializer_class = InstagramPhotoSerializer


class NewArrivalsAPIView(generics.ListAPIView):
    serializer_class = ProductListSerializer

    def get_queryset(self):
        last_30_days = timezone.now() - timedelta(days=30)
        return Product.objects.filter(created_at__gte=last_30_days).order_by('-created_at')


class FeaturedProductsAPIView(generics.ListAPIView):
    serializer_class = ProductListSerializer

    def get_queryset(self):
        return Product.objects.filter(is_featured=True).order_by('-created_at')
