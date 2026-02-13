from django.urls import path

from .views import MessageListCreateView

urlpatterns = [
    path(
        "chat/rooms/<int:order_id>/messages/",
        MessageListCreateView.as_view(),
        name="chat-messages",
    ),
]
