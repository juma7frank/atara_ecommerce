from django.shortcuts import render
from rest_framework import generics
from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer


# Create your views here.
class CategoryListView(generics.ListAPIView):
    """
    This view that handles returning a list of all active Categories.
    When React sends a GET request here, it gets a clean list of collections.
    """

    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class ProductListView(generics.ListAPIView):
    """
    This view handles returning a list of all active Products.
    It includes prefetching their nested variants and categories for optimal database speed.
    """

    queryset = (
        Product.objects.filter(is_active=True)
        .select_related("category")
        .prefetch_related("variants")
    )
    serializer_class = ProductSerializer

# CHANGED: Inherit from RetreiveAPIView, instead of ListAPIView!
# This is because we want to retrievea single object by its lookup field.
class ProductDetailView(generics.RetrieveAPIView):
    """
    This view handles showing the details of a SINGLE product when clicked.
    It uses the unique 'slug' field to find the correct product.
    """

    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductSerializer
    lookup_field = "slug"
