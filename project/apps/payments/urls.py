from django.urls import path
from .views import PaymentViewSet

urlpatterns = [
    path("wallet/", PaymentViewSet.as_view({"get": "wallet"}), name="payment-wallet"),
    path("wallet/topup/", PaymentViewSet.as_view({"post": "topup"}), name="payment-topup"),
    path("transactions/", PaymentViewSet.as_view({"get": "transactions"}), name="payment-transactions"),
    path("methods/", PaymentViewSet.as_view({"get": "methods"}), name="payment-methods"),
]
