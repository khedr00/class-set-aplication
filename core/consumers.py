import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.generic.websocket import AsyncJsonWebsocketConsumer

class HallConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.hall_id = self.scope['url_route']['kwargs']['hall_id']
        self.room_group_name = f'hall_{self.hall_id}'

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

    async def send_reservation_update(self, event):
        await self.send(text_data=json.dumps(event['data']))

class ApprovalConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.request_id = self.scope['url_route']['kwargs']['request_id']
        self.group_name = f"approval_{self.request_id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def approval_decided(self, event):
        # يرسل {"approved": true/false}
        await self.send_json(event["data"])        
