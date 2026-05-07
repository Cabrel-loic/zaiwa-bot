from django.urls import path
from .views import *

app_name = 'chat'


urlpatterns = [
    path('', ChatListView.as_view(), name='chat_list'),
    path('create/', ChatCreateView.as_view(), name='chat_create'),
    path('update/<int:pk>/', ChatUpdateView.as_view(), name='chat_update'),
    path('delete/<int:pk>/', ChatDeleteView.as_view(), name='chat_delete'),
    path('chat/<int:pk>/', ChatDetailView.as_view(), name='chat'),
    path('analytics/', AnalyticsDashboardView.as_view(), name='analytics'),
    path('api/analytics/', analytics_api, name='analytics_api'),
]