from django.urls import path

from .views import ClickWebhookView, PaymeWebhookView, PaymentCreateView

urlpatterns = [
    path("payments/create/", PaymentCreateView.as_view(), name="payment-create"),
    path(
        "payments/webhook/payme/", PaymeWebhookView.as_view(), name="payme-webhook"
    ),
    path(
        "payments/webhook/click/", ClickWebhookView.as_view(), name="click-webhook"
    ),
]
