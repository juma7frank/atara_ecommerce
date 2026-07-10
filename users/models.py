from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager


# Create your models here.
class CustomUserManager(BaseUserManager):
    """a custom manager to handle user creation since we are removing the 'username' field."""

    def create_user(self, email, password=None, **extra_fields):
        """A method for creating a regular user using an email and a password."""
        if not email:
            raise ValueError("The Email field must be set.")
        # Normalize the email by lowering the domain part.
        email = self.normalize_email(email)
        extra_fields.setdefault("is_active", True)
        user = self.model(email=email, **extra_fields)
        # Now, harsh the password securely.
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """A method for handling superuser creation from the terminal."""
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True")

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """Our main User's table, which extends Django's base user functionality."""

    # Remove the default username field completely.
    username = None
    # Set email to be unique, and use it as the primary identifier.
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    # Link our customer manager to this model.
    objects = CustomUserManager()
    # Tell Django to log in users using their email instead of a username.
    USERNAME_FIELD = "email"
    # Required fields when running createsuperuser via terminal (email & password are automaic)
    REQUIRED_FIELDS = []

    def __str__(self):
        """Return the string representation of the email."""
        return self.email


class Profile(models.Model):
    """A profile table to track the user's defualt shipping/billing address."""

    # Link one profile to exactly one user. If the user is deleted, remove their profile.
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    shipping_address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    postal_code = models.CharField(max_length=20, blank=True, null=True)
    country = models.CharField(max_length=100, default="Kenya")

    def __str__(self):
        """Return the string representation of the profile."""
        return f"Profile for {self.user.email}"
