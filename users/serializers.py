from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Profile

# Fetch the active custom User model we defined.
User = get_user_model()


class ProfileSerializer(serializers.ModelSerializer):
    """This serializer handles profile information like shipping address."""

    class Meta:
        model = Profile
        fields = ["shipping_address", "city", "postal_code", "country"]


class RegisterSerializer(serializers.ModelSerializer):
    """This serializer handles account registration validation and creation."""

    # Enforce password fields to be secure input strings.
    password = serializers.CharField(
        write_only=True, required=True, style={"input_type": "password"}
    )

    class Meta:
        model = User
        fields = ["email", "password", "phone_number"]

    def create(self, validated_data):
        """Custom override function to handle saving a new user securely."""
        # Exract data and creates the user through our CustomUserManager to ensure password hashing.
        user = User.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            phone_number=validated_data["phone_number"],
        )
        return user
