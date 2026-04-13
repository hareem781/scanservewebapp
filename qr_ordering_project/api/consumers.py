import json
from channels.generic.websocket import AsyncWebsocketConsumer

class RestaurantConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.restaurant_id = self.scope['url_route']['kwargs']['restaurant_id']
        self.room_group_name = f'restaurant_{self.restaurant_id}'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    # Receive message from room group
    async def restaurant_message(self, event):
        message = event['message']
        type = event.get('msg_type', 'info')

        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'type': type,
            'message': message
        }))

class GlobalAdminConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # Join global admin group
        self.room_group_name = 'global_admin_updates'
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def admin_message(self, event):
        message = event['message']
        msg_type = event.get('msg_type', 'info')
        await self.send(text_data=json.dumps({
            'type': msg_type,
            'message': message
        }))
