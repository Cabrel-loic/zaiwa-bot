import json

from django.db.models import Count, Max, Q
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import View
from django.contrib import messages
from django.urls import reverse_lazy
from django.http import JsonResponse
from .models import Chat, Message
from .forms import ChatForm
from .services import AnalyticsService


class ChatListView(LoginRequiredMixin, ListView):
    """Chat list"""
    model = Chat
    template_name = 'chat/chat_list.html'
    context_object_name = 'chats'

    def get_queryset(self):
        """Return chats owned by the current user with list metadata."""
        queryset = (
            Chat.objects.filter(owner=self.request.user)
            .annotate(
                message_count=Count('message', distinct=True),
                last_message_at=Max('message__timestamp'),
            )
        )

        search_query = self.request.GET.get('q', '').strip()
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query) | Q(description__icontains=search_query)
            )

        sort = self.request.GET.get('sort', 'recent')
        sort_map = {
            'recent': ['-updated_at'],
            'oldest': ['created_at'],
            'name': ['name', '-updated_at'],
            'activity': ['-last_message_at', '-updated_at'],
        }
        ordering = sort_map.get(sort, sort_map['recent'])
        return queryset.order_by(*ordering)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        selected_sort = self.request.GET.get('sort', 'recent')
        if selected_sort not in {'recent', 'oldest', 'name', 'activity'}:
            selected_sort = 'recent'

        context['search_query'] = self.request.GET.get('q', '').strip()
        context['selected_sort'] = selected_sort
        context['chat_count'] = context['chats'].count()
        return context

class ChatCreateView(LoginRequiredMixin, CreateView):
    """Create a new chat."""
    model = Chat
    form_class = ChatForm
    template_name = 'chat/chat_form.html'
    success_url = reverse_lazy('chat:chat_list')

    def form_valid(self, form):
        """Set the owner of the chat to the current user."""
        form.instance.owner = self.request.user
        messages.success(self.request, 'Chat created successfully!')
        return super().form_valid(form)

class ChatUpdateView(LoginRequiredMixin, UpdateView):
    """Update a chat."""
    model = Chat
    form_class = ChatForm
    template_name = 'chat/chat_form.html'
    success_url = reverse_lazy('chat:chat_list')

    def get_queryset(self):
        """Return chats owned by the current user."""
        return Chat.objects.filter(owner=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, 'Chat updated successfully!')
        return super().form_valid(form)


class ChatDeleteView(LoginRequiredMixin, DeleteView):
    """Delete a chat."""
    model = Chat
    template_name = 'chat/chat_confirm_delete.html'
    success_url = reverse_lazy('chat:chat_list')

    def get_queryset(self):
        """Return chats owned by the current user."""
        return Chat.objects.filter(owner=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'Chat deleted successfully!')
        return super().delete(request, *args, **kwargs)
    
class ChatDetailView(LoginRequiredMixin, View):
    """Chat detail view to display messages."""
    template_name = 'chat/chat.html'

    def get(self, request, *args, **kwargs):
        chat = get_object_or_404(Chat, pk=kwargs['pk'], owner=request.user)
        chat_messages = chat.message_set.all()
        chats = Chat.objects.filter(owner=request.user).order_by('-created_at')
        context = {
            'chat': chat,
            'chat_messages': chat_messages,
            'chats': chats
        }
        return render(request, self.template_name, context)


class AnalyticsDashboardView(LoginRequiredMixin, TemplateView):
    """Analytics dashboard view."""
    template_name = 'chat/analytics_dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        days = int(self.request.GET.get('days', 30))
        user_analytics = AnalyticsService.get_user_analytics(self.request.user, days)
        context['user_analytics'] = user_analytics
        context['selected_days'] = days
        context['user_daily_trends_json'] = json.dumps(user_analytics['daily_stats'])
        context['recent_messages'] = AnalyticsService.get_recent_messages(self.request.user, days, limit=12)

        if self.request.user.is_staff:
            system_analytics = AnalyticsService.get_system_analytics(days)
            context['system_analytics'] = system_analytics
            top_users = AnalyticsService.get_top_users(days, limit=10)
            context['top_users'] = top_users
            context['system_daily_trends_json'] = json.dumps(system_analytics['daily_stats'])

        return context


def analytics_api(request):
    """API endpoint for analytics data."""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)
    
    days = int(request.GET.get('days', 30))
    analytics_type = request.GET.get('type', 'user')
    
    if analytics_type == 'user':
        data = AnalyticsService.get_user_analytics(request.user, days)
    elif analytics_type == 'system' and request.user.is_staff:
        data = AnalyticsService.get_system_analytics(days)
    elif analytics_type == 'top_users' and request.user.is_staff:
        data = list(AnalyticsService.get_top_users(days, limit=10))
    elif analytics_type == 'daily_trends' and request.user.is_staff:
        data = [
            {
                'date': row['date'].isoformat(),
                'total_messages': row['total_messages'],
                'average_response_time': round(row['average_response_time'] or 0, 2),
                'error_count': row['error_count'],
            }
            for row in AnalyticsService.get_daily_message_trends(days)
        ]
    else:
        return JsonResponse({'error': 'Invalid analytics type or insufficient permissions'}, status=400)
    
    return JsonResponse(data, safe=False)
