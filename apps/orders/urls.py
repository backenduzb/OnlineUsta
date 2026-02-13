from django.urls import path

from .views import (
    OrderAcceptView,
    OrderCancelView,
    OrderCompleteView,
    OrderDetailView,
    OrderListCreateView,
    OrderStartView,
)

urlpatterns = [
    path("orders/", OrderListCreateView.as_view(), name="order-list-create"),
    path("orders/<int:pk>/", OrderDetailView.as_view(), name="order-detail"),
    path("orders/<int:pk>/accept/", OrderAcceptView.as_view(), name="order-accept"),
    path("orders/<int:pk>/start/", OrderStartView.as_view(), name="order-start"),
    path("orders/<int:pk>/complete/", OrderCompleteView.as_view(), name="order-complete"),
    path("orders/<int:pk>/cancel/", OrderCancelView.as_view(), name="order-cancel"),
]
