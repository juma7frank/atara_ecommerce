"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # The default Django admin panel.
    path("admin/", admin.site.urls),
    # Directs any product-related API requests to our product app urls.
    path("api/products/", include("products.urls")),
    # Include our new Payments routing group.
    path("api/payments/", include("payments.urls")),
    # Connects the user routing table to the main configuration file.
    path("api/users/", include("users.urls")),
    # Directs order and checkout requests to the orders app urls routing mapping.
    path("api/orders/", include("orders.urls")),
]

# Importantly, tell Django where to for media/uploaded product images during development.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
