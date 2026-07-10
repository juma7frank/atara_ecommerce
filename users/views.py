"""File of views that processes incoming registration submissions and generates authentication tokens."""

from django.shortcuts import render
from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from .serializers import RegisterSerializer


# Create your views here.
class RegisterAPIView(generics.CreateAPIView):
    """This view handles new customer registration."""

    serializer_class = RegisterSerializer

    # Override post response to automatically hand the new user an auth token instantly upon registration.
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Generate a unique token for the newly registered user.
        token, created = Token.objects.get_or_create(user=user)

        return Response(
            {"user_id": user.id, "email": user.email, "token": token.key},
            status=status.HTTP_201_CREATED,
        )


class LoginAPIView(ObtainAuthToken):
    """This view handles standard email-password user login."""

    # ObtainAuthToken is built into Django REST Framework, we just extend it slightly.
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]

        # Fetch or generate their existing authentication key token.
        token, created = Token.objects.get_or_create(user=user)

        return Response(
            {"token": token.key, "user.id": user.pk, "email": user.email},
            status=status.HTTP_200_OK,
        )
