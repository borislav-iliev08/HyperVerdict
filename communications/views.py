from django.contrib.auth.mixins import LoginRequiredMixin,PermissionRequiredMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView

from communications.forms import MessageCreateForm, MessageEditForm
from communications.models import Conversation, Message


# Create your views here.
class ConversationsListView(LoginRequiredMixin,PermissionRequiredMixin,ListView):
    model = Conversation
    context_object_name = 'conversations'
    template_name = 'communication/list.html'
    permission_required = 'communications.view_conversation'

    def get_queryset(self):
        query = Conversation.objects.filter(
            Q(client=self.request.user.profile)|
            Q(expert=self.request.user.profile)).select_related('client__user','expert__user').order_by('-created_at')

        return query


class ConversationDetailsView(LoginRequiredMixin,PermissionRequiredMixin,DetailView):
    model = Conversation
    template_name = 'communication/details.html'
    permission_required = 'communications.view_conversation'

    def get_queryset(self):
        query = (Conversation.objects.filter(
            Q(client=self.request.user.profile)|
            Q(expert=self.request.user.profile)).
                 select_related('client__user','expert__user').order_by('-created_at'))

        return query

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        Message.objects.filter(
            conversation=self.object,
            is_read=False).exclude(sender=self.request.user.profile).update(is_read=True)

        context['messages'] = self.object.message_set.select_related('sender__user').order_by('created_at')
        context['form'] = MessageCreateForm()
        return context


class MessageCreateView(LoginRequiredMixin,PermissionRequiredMixin,CreateView):
    model = Message
    form_class = MessageCreateForm
    template_name = 'communication/details.html'
    permission_required = 'communications.add_message'

    def dispatch(self, request, *args, **kwargs):
        self.conversation = get_object_or_404(Conversation.objects.filter(
                Q(client=request.user.profile) |
                Q(expert=request.user.profile)),pk=self.kwargs['pk'])

        return super().dispatch(request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        return redirect('conversation-detail', pk=self.conversation.pk)

    def form_valid(self, form):
        message = form.save(commit=False)
        message.conversation = self.conversation
        message.sender = self.request.user.profile
        message.save()

        self.conversation.save()
        return redirect('conversation-detail',pk=self.conversation.pk)

    def form_invalid(self, form):
        self.object = self.conversation
        (Message.objects.filter(
            conversation=self.conversation,
            is_read=False).exclude(sender=self.request.user.profile).update(is_read=True))

        context = self.get_context_data(form=form)
        context['messages'] = self.conversation.message_set.select_related('sender__user').order_by('created_at')
        return self.render_to_response(context)

    def get_success_url(self):
        return reverse_lazy('conversation-detail', kwargs={'pk': self.conversation.pk})


class MessageEditView(LoginRequiredMixin,PermissionRequiredMixin,UpdateView):
    model = Message
    form_class = MessageEditForm
    template_name = 'communication/message-edit.html'
    permission_required = 'communications.change_message'


    def get_queryset(self):
        profile = self.request.user.profile
        return Message.objects.filter(
            Q(sender=profile, is_deleted=False) &
            (Q(conversation__client=profile) | Q(conversation__expert=profile))).select_related('conversation')

    def get_success_url(self):
        return reverse_lazy('conversation-detail', kwargs={'pk': self.object.conversation_id})


class MessageSoftDeleteView(LoginRequiredMixin,PermissionRequiredMixin,View):
    http_method_names = ['post']
    permission_required = 'communications.change_message'

    def post(self, request, *args, **kwargs):
        profile = request.user.profile
        message = get_object_or_404(Message.objects.filter(
                Q(sender=profile, is_deleted=False) &
                (Q(conversation__client=profile) | Q(conversation__expert=profile))).select_related('conversation'),pk=kwargs['pk'],)

        conversation_id = message.conversation_id
        message.content = 'Message was deleted'
        message.is_deleted = True
        message.save(update_fields=['content', 'is_deleted'])
        return redirect('conversation-detail', pk=conversation_id)
