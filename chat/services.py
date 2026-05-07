from datetime import timedelta

from django.db import models
from django.db.models import Avg, Count, Max
from django.db.models.functions import TruncDate
from django.utils import timezone

from .models import Message


class AnalyticsService:
    """Analytics helpers backed by message-level telemetry."""

    @staticmethod
    def _date_window(days):
        end_at = timezone.now()
        start_at = end_at - timedelta(days=max(days - 1, 0))
        return start_at, end_at

    @classmethod
    def _base_queryset(cls, days):
        start_at, end_at = cls._date_window(days)
        return Message.objects.filter(timestamp__range=[start_at, end_at])

    @staticmethod
    def _serialize_daily_stats(queryset):
        return [
            {
                'date': row['date'].isoformat(),
                'message_count': row['message_count'],
                'avg_response_time': round(row['avg_response_time'] or 0, 2),
                'error_count': row['error_count'],
            }
            for row in queryset
        ]

    @classmethod
    def _daily_breakdown(cls, queryset):
        return cls._serialize_daily_stats(
            queryset.annotate(date=TruncDate('timestamp'))
            .values('date')
            .annotate(
                message_count=Count('id'),
                avg_response_time=Avg('response_time_seconds'),
                error_count=Count('id', filter=models.Q(response_status=Message.ResponseStatus.ERROR)),
            )
            .order_by('date')
        )

    @classmethod
    def get_user_analytics(cls, user, days=30):
        """Get analytics for a specific user."""
        analytics = cls._base_queryset(days).filter(user=user)
        totals = analytics.aggregate(
            total_messages=Count('id'),
            average_response_time=Avg('response_time_seconds'),
        )
        daily_stats = cls._daily_breakdown(analytics)
        peak_day = max(daily_stats, key=lambda row: row['message_count'], default=None)

        return {
            'total_messages': totals['total_messages'] or 0,
            'average_response_time': round(totals['average_response_time'] or 0, 2),
            'active_days': len(daily_stats),
            'messages_per_day': round((totals['total_messages'] or 0) / max(len(daily_stats), 1), 1) if daily_stats else 0,
            'peak_day': peak_day,
            'daily_stats': daily_stats,
        }

    @classmethod
    def get_system_analytics(cls, days=30):
        """Get system-wide analytics."""
        analytics = cls._base_queryset(days)
        totals = analytics.aggregate(
            total_messages=Count('id'),
            average_response_time=Avg('response_time_seconds'),
            total_users=Count('user', distinct=True),
            total_chats=Count('chat', distinct=True),
            slowest_response=Max('response_time_seconds'),
        )
        daily_stats = cls._daily_breakdown(analytics)

        return {
            'total_messages': totals['total_messages'] or 0,
            'total_users': totals['total_users'] or 0,
            'total_chats': totals['total_chats'] or 0,
            'average_response_time': round(totals['average_response_time'] or 0, 2),
            'slowest_response': round(totals['slowest_response'] or 0, 2),
            'daily_stats': daily_stats,
        }

    @classmethod
    def get_chat_analytics(cls, chat, days=30):
        """Get analytics for a specific chat."""
        analytics = cls._base_queryset(days).filter(chat=chat)
        totals = analytics.aggregate(
            total_messages=Count('id'),
            average_response_time=Avg('response_time_seconds'),
        )
        return {
            'total_messages': totals['total_messages'] or 0,
            'average_response_time': round(totals['average_response_time'] or 0, 2),
            'daily_stats': cls._daily_breakdown(analytics),
        }

    @classmethod
    def get_top_users(cls, days=7, limit=10):
        """Get top users by message count."""
        return (
            cls._base_queryset(days)
            .values('user__username')
            .annotate(
                total_messages=Count('id'),
                avg_response_time=Avg('response_time_seconds'),
            )
            .order_by('-total_messages')[:limit]
        )

    @classmethod
    def get_daily_message_trends(cls, days=30, user=None):
        """Get daily message and response-time trends."""
        queryset = cls._base_queryset(days)
        if user is not None:
            queryset = queryset.filter(user=user)

        return (
            queryset.annotate(date=TruncDate('timestamp'))
            .values('date')
            .annotate(
                total_messages=Count('id'),
                average_response_time=Avg('response_time_seconds'),
                error_count=Count('id', filter=models.Q(response_status=Message.ResponseStatus.ERROR)),
            )
            .order_by('date')
        )

    @classmethod
    def get_recent_messages(cls, user, days=30, limit=10):
        """Get recent message telemetry rows for the dashboard table."""
        return (
            cls._base_queryset(days)
            .filter(user=user)
            .select_related('chat')
            .order_by('-timestamp')[:limit]
        )
