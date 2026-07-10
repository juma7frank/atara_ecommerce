from django.urls import path
from .views import CategoryListView, ProductListView, ProductDetailView

# Define the URL routes for the products API endpoints
urlpatterns = [
    # Route for viewing all categories: e.g., /api/products/categories/
    path("categories/", CategoryListView.as_view(), name="category-list"),
    # Route for viewing all products: e.g., /api/products/
    path("", ProductListView.as_view(), name="product-list"),
    # Route for viewing a specific product details: e.g., /api/products/the-silk-scrunchie/
    path("<slug:slug>/", ProductDetailView.as_view(), name="product-detail"),
]
