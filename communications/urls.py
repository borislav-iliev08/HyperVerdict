from django.urls import path

from communications.views import (
    ConversationDetailsView,
    ConversationsListView,
    MessageCreateView,
    MessageEditView,
    MessageSoftDeleteView,
)

urlpatterns = [
    path('', ConversationsListView.as_view(), name='conversation-list'),
    path('<int:pk>/', ConversationDetailsView.as_view(), name='conversation-detail'),
    path('send/<int:pk>/', MessageCreateView.as_view(), name='message-create'),
    path('edit/<int:pk>/', MessageEditView.as_view(), name='message-edit'),
    path('delete/<int:pk>/', MessageSoftDeleteView.as_view(), name='message-delete'),
]
