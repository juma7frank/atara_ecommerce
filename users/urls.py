from django.urls import path
from .views import RegisterAPIView, LoginAPIView

urlpatterns = [
    # Route for account registration: /api/users/register/
    path("register/", RegisterAPIView.as_view(), name="auth-register"),
    # Route for logging in: /api/users/login/
    path("login/", LoginAPIView.as_view(), name="auth-login"),
]
