from django.db import models


# Create your models here.
class Category(models.Model):
    """Organize the scrunchies."""

    name = models.CharField(max_length=100, unique=True)
    # A slug is a URL-friendly version of the name (e.g, "Oversized Silk" -> "oversized-silk")
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        """Return the string representation of the category."""
        return self.name


class Product(models.Model):
    """The individual scrunchie itself, holding the general description, and the base price."""

    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="products"
    )
    name = models.CharField(max_length=200)
    # A slug is a URL friendly text (e.g., "Silk scrunchies" becomes "silk scrunchies")
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField()
    base_price = models.DecimalField(max_digits=6, decimal_places=2)  # e.g 12.99
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """Return the string representation of the scrunchie."""
        return self.name


class ProductVariant(models.Model):
    """Specify the exact color, material, stock(inventory) and any specific price of the product."""

    # Material choices.
    MATERIAL_CHOICES = [
        ("SILK", "Silk"),
        ("SATIN", "Satin"),
        ("VELVET", "Velvet"),
        ("COTTON", "Cotton"),
    ]

    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="variants"
    )
    color = models.CharField(max_length=50)  # e.g "Blush Pink", "Midnight Black"
    material = models.CharField(
        max_length=20, choices=MATERIAL_CHOICES, default="SATIN"
    )

    # Inventory track: How many of this exact combination do we have left?
    stock = models.PositiveIntegerField(default=0)

    # Optional image field for this specific variant.
    image = models.ImageField(upload_to="products/variants/", blank=True, null=True)

    def __str__(self):
        """Return the string representation of the variant."""
        return f"{self.product.name} - {self.color} - ({self.get_material_display()})"
