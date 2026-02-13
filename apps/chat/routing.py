from django.urls import path

from .consumers import ChatConsumer

websocket_urlpatterns = [
    path("ws/chat/order/<int:order_id>/", ChatConsumer.as_asgi()),
]
