from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.utils import timezone

from apps.orders.models import Order

from .models import Message, Room


class ChatConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.order_id = self.scope["url_route"]["kwargs"]["order_id"]
        self.user = self.scope.get("user")

        if not self.user or not self.user.is_authenticated:
            await self.close()
            return

        order, room = await self._get_order_and_room(self.order_id, self.user.id)
        if not order:
            await self.close()
            return

        self.room = room
        self.room_group_name = f"order_{self.order_id}"
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "room_group_name"):
            await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive_json(self, content, **kwargs):
        action = content.get("action")
        if action == "send_message":
            text = (content.get("text") or "").strip()
            if not text:
                return
            message = await self._create_message(self.room.id, self.user.id, text)
            payload = {
                "id": message.id,
                "text": message.text,
                "sender_id": message.sender_id,
                "created_at": message.created_at.isoformat(),
            }
            await self.channel_layer.group_send(
                self.room_group_name, {"type": "chat.message", "message": payload}
            )
            await self.send_json(
                {
                    "action": "message_ack",
                    "message_id": message.id,
                    "created_at": message.created_at.isoformat(),
                }
            )
        elif action == "typing":
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "chat.typing",
                    "user_id": self.user.id,
                },
            )
        elif action == "read_receipt":
            message_ids = content.get("message_ids", [])
            if message_ids:
                await self._mark_read(self.room.id, self.user.id, message_ids)
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        "type": "chat.read_receipt",
                        "user_id": self.user.id,
                        "message_ids": message_ids,
                        "read_at": timezone.now().isoformat(),
                    },
                )

    async def chat_message(self, event):
        await self.send_json({"action": "message", **event["message"]})

    async def chat_typing(self, event):
        await self.send_json({"action": "typing", "user_id": event["user_id"]})

    async def chat_read_receipt(self, event):
        await self.send_json(
            {
                "action": "read_receipt",
                "user_id": event["user_id"],
                "message_ids": event["message_ids"],
                "read_at": event["read_at"],
            }
        )

    @database_sync_to_async
    def _get_order_and_room(self, order_id, user_id):
        try:
            order = Order.objects.select_related("client", "master").get(id=order_id)
        except Order.DoesNotExist:
            return None, None

        if order.client_id != user_id and order.master_id != user_id:
            return None, None

        room, _ = Room.objects.get_or_create(order=order)
        return order, room

    @database_sync_to_async
    def _create_message(self, room_id, user_id, text):
        return Message.objects.create(room_id=room_id, sender_id=user_id, text=text)

    @database_sync_to_async
    def _mark_read(self, room_id, user_id, message_ids):
        Message.objects.filter(
            room_id=room_id, id__in=message_ids
        ).exclude(sender_id=user_id).update(is_read=True, read_at=timezone.now())
