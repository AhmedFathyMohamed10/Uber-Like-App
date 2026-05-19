from django.urls import path
from .views import AuthViewSet, CustomTokenRefreshView

urlpatterns = [
    path("register/", AuthViewSet.as_view({"post": "register"}), name="auth-register"),
    path("verify-otp/", AuthViewSet.as_view({"post": "verify_otp"}), name="auth-verify-otp"),
    path("login/", AuthViewSet.as_view({"post": "login"}), name="auth-login"),
    path("me/", AuthViewSet.as_view({"get": "me", "patch": "me"}), name="auth-me"),
    path("change-password/", AuthViewSet.as_view({"post": "change_password"}), name="auth-change-password"),
    path("forgot-password/", AuthViewSet.as_view({"post": "forgot_password"}), name="auth-forgot-password"),
    path("logout/", AuthViewSet.as_view({"post": "logout"}), name="auth-logout"),
    path("token/refresh/", CustomTokenRefreshView.as_view(), name="token-refresh"),
]
