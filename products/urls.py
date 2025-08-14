from django.urls import path
from .views import (
    CategoryProductsView,
    FeaturedProductsAPIView,
    InstagramPhotoListCreateAPIView,
    NewArrivalsAPIView,
    ProductListView,
    ProductDetailView,
    CategoryListView,
    RelatedProductsView,
)

urlpatterns = [
    path('categories/', CategoryListView.as_view(), name='category-list'),
    path('categories/<slug:slug>/products/', CategoryProductsView.as_view(), name='category-products'),
    
    # Specific endpoints first
    path('instagram-photos/', InstagramPhotoListCreateAPIView.as_view(), name='instagram-photos'),
    path('new-arrivals/', NewArrivalsAPIView.as_view(), name='new-arrivals'),
    path('featured/', FeaturedProductsAPIView.as_view(), name='featured-products'),
    
    # Product list should come before product detail
    path('', ProductListView.as_view(), name='product-list'),
    
    # Product detail and related products (slug-based) at the end
    path('<slug:slug>/related/', RelatedProductsView.as_view(), name='related-products'),
    path('<slug:slug>/', ProductDetailView.as_view(), name='product-detail'),
]
