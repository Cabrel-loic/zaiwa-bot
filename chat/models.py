from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Chat(models.Model):
    """
    Chat model representing a conversation between users.
    """
    name = models.CharField(max_length=200, verbose_name='Chat Name')
    description = models.TextField(blank=True, verbose_name='Chat Description')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')
    owner = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Owner')

    class Meta:
        verbose_name = 'Chat'
        verbose_name_plural = 'Chats'
        ordering = ['-created_at']

    def __str__(self):
        return str(self.name)
    
class Message(models.Model):
    class ResponseStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        SUCCESS = 'success', 'Success'
        ERROR = 'error', 'Error'

    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, verbose_name='Chat')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='User')
    message = models.TextField(verbose_name='Message')
    response = models.TextField(blank=True, verbose_name='Response')
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name='Date')
    responded_at = models.DateTimeField(null=True, blank=True, verbose_name='Responded At')
    response_time_seconds = models.FloatField(null=True, blank=True, verbose_name='Response Time (seconds)')
    response_status = models.CharField(
        max_length=20,
        choices=ResponseStatus.choices,
        default=ResponseStatus.PENDING,
        verbose_name='Response Status',
    )

    class Meta:
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'
        ordering = ['timestamp']
        indexes = [
            models.Index(fields=['timestamp']),
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['chat', 'timestamp']),
            models.Index(fields=['response_status', 'timestamp']),
        ]

    def __str__(self):
        return f'Message from {self.user} in {self.chat.name} at {self.timestamp}'