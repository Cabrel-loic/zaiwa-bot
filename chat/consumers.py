import json
import ollama
import markdown2
import asyncio
import time
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Chat, Message
from asgiref.sync import sync_to_async


User = get_user_model()
MODEL_NAME = "deepseek-r1:7b"

class ChatConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        """Handle WebSocket connection."""
        if not self.scope['user'].is_authenticated:
            await self.close()
            return
            
        self.chat_id = self.scope['url_route']['kwargs']['chat_id']
        self.room_group_name = f'chat_{self.chat_id}'
        
        # Verify user owns the chat
        chat = await self.get_chat(self.chat_id)
        if not chat:
            await self.close()
            return
            
        await self.channel_layer.group_add(
            self.room_group_name, 
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        """Handle WebSocket disconnection."""
        await self.channel_layer.group_discard(
            self.room_group_name, 
            self.channel_name
        )

    async def receive(self, text_data):
        """Handle incoming WebSocket messages."""
        data = json.loads(text_data)
        user_message = data.get('message', '').strip()
        if not user_message:
            return

        # Start timing the response
        start_time = time.time()

        # Resend User message to the frontend
        await self.send(text_data=json.dumps({
            'message': user_message,
            'sender': 'user'
        }))

        # Get the chat and its messages
        chat = await self.get_chat(self.chat_id)

        if not chat:
            return

        # Save user message first so it is never lost.
        message_obj = await self.create_message(chat, self.scope['user'], user_message)

        # Stream AI response
        raw_markdown_response = ""
        formatted_html_response = ""
        response_failed = False
        try:
            stream = ollama.chat(
                model=MODEL_NAME,
                messages=[{
                    "role": "user",
                    "content": user_message
                }],
                stream=True
            )

            for chunk in stream:
                raw_markdown_response += chunk['message']['content']
                formatted_html_response = markdown2.markdown(raw_markdown_response)

                # send chunks immediately to the frontend
                await self.send(text_data=json.dumps({
                    'message': formatted_html_response,
                    'sender': 'ai'
                }))

                await asyncio.sleep(0.001) # Simulate delay for streaming effect
        except Exception as exc:
            response_failed = True
            formatted_html_response = (
                "<p><strong>DeepSeek error:</strong> could not generate a response right now.</p>"
                f"<p><code>{str(exc)}</code></p>"
            )
            await self.send(text_data=json.dumps({
                'message': formatted_html_response,
                'sender': 'ai'
            }))

        # Calculate response time
        end_time = time.time()
        response_time = end_time - start_time

        # Save/update the AI response even when generation fails.
        await self.update_message_response(
            message_obj,
            formatted_html_response,
            response_time,
            is_error=response_failed,
        )

        # Explicit completion event so frontend can stop the typing indicator.
        await self.send(text_data=json.dumps({
            'event': 'ai_response_complete',
        }))

    @sync_to_async
    def get_chat(self, chat_id):
        """Fetch chat from the database."""
        try:
            chat = Chat.objects.get(id=chat_id, owner=self.scope['user'])
            return chat
        except Chat.DoesNotExist:
            return None
        
    @sync_to_async
    def save_message(self, chat, user, user_message, ai_response):
        """Save user and AI messages to the database."""
        Message.objects.create(
            chat=chat,
            user=user,
            message=user_message,
            response=ai_response,
        )

    @sync_to_async
    def create_message(self, chat, user, user_message):
        """Persist a user message immediately with empty response."""
        return Message.objects.create(
            chat=chat,
            user=user,
            message=user_message,
            response='',
            response_status=Message.ResponseStatus.PENDING,
        )

    @sync_to_async
    def update_message_response(self, message_obj, ai_response, response_time, is_error=False):
        """Attach the AI response and telemetry to the existing message record."""
        message_obj.response = ai_response
        message_obj.responded_at = timezone.now()
        message_obj.response_time_seconds = response_time
        message_obj.response_status = (
            Message.ResponseStatus.ERROR if is_error else Message.ResponseStatus.SUCCESS
        )
        message_obj.save(
            update_fields=['response', 'responded_at', 'response_time_seconds', 'response_status']
        )
