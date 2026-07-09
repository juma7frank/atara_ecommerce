from rest_framework import serializers
from .models import Category, Product, ProductVariant


class CategorySerializers(serializers.ModelSerializer):
    """This serializer converts Categories models into JSON format."""

    class Meta:
        model = Category
        # Specify exactly which fields we want to expose to React.
        fields = ["id", "name", "slug", "description"]


class ProductVariantSerializer(serializers.ModelSerializer):
    """This serializer handles individual product variant (specific colors/materials/stock)."""

    # We use get_material_display to return "Satin" instead of just "SATIN".
    material_name = serializers.CharField(source="get_material_name", read_only=True)

    class Meta:
        model = ProductVariant
        fields = ["id", "color", "material", "material_name", "stock", "image"]


class ProductSerializer(serializers.ModelSerializer):
    """This serializer merges everything together for a complete Product detail view."""

    # Nest the Category details directly inside the product.
    category = CategorySerializers(read_only=True)
    # Nest all the related variants inside this product (e.g, all color options for a single design)
    variants = ProductVariantSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "category",
            "name",
            "slug",
            "description",
            "base_price",
            "variants",
            "created_at",
        ]
