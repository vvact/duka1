# products/filters.py
import django_filters
from django.utils import timezone
from datetime import timedelta
from .models import Product

class ProductFilter(django_filters.FilterSet):
    featured = django_filters.BooleanFilter(field_name='is_featured')
    new_arrivals = django_filters.BooleanFilter(method='filter_new_arrivals')

    class Meta:
        model = Product
        fields = ['featured', 'new_arrivals']

    def filter_new_arrivals(self, queryset, name, value):
        if value:
            last_30_days = timezone.now() - timedelta(days=30)
            return queryset.filter(created_at__gte=last_30_days)
        return queryset
