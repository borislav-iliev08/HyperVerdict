from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

from accounts.models import ProfileBaseUser
from communications.models import Conversation, Message


class CommunicationsViewsTests(TestCase):

    def setUp(self):
        self.client_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.CL)
        self.expert_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.EX)

        self.outsider = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.CL)
        self.outsider_expert = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.EX)

        self.conversation = baker.make(Conversation,client=self.client_user.profile,expert=self.expert_user.profile)
        self.other_conversation = baker.make(Conversation,client=self.outsider.profile,expert=self.outsider_expert.profile)


        self.client_user.groups.clear()
        self.expert_user.groups.clear()
        self.outsider.groups.clear()
        self.outsider_expert.groups.clear()

    def grant_permission(self, codename, user=None):
        permission = Permission.objects.get(
            content_type__app_label='communications',codename=codename)
        (user or self.client_user).user_permissions.add(permission)

    def make_message(self, sender=None, conversation=None, **kwargs):
        return baker.make(
            Message,
            sender=sender or self.expert_user.profile,
            conversation=conversation or self.conversation,
            content='Test message',
            **kwargs)


    def test_conversation_list_view_participant_only(self):
        self.grant_permission('view_conversation')
        self.client.force_login(self.client_user)

        response = self.client.get(reverse('conversation-list'))

        results = list(response.context['conversations'])

        self.assertEqual(response.status_code, 200)
        self.assertIn(self.conversation, results)
        self.assertNotIn(self.other_conversation, results)

    def test_conversation_list_view_without_permission(self):
        self.client.force_login(self.client_user)

        response = self.client.get(reverse('conversation-list'))

        self.assertEqual(response.status_code, 403)


    def test_conversation_detail_marks_incoming_messages_as_read(self):
        incoming_message = self.make_message(is_read=False)
        own_message = self.make_message(sender=self.client_user.profile,is_read=False)

        self.grant_permission('view_conversation')
        self.client.force_login(self.client_user)

        response = self.client.get(reverse('conversation-detail', kwargs={'pk': self.conversation.pk}))

        incoming_message.refresh_from_db()
        own_message.refresh_from_db()

        self.assertEqual(response.status_code, 200)
        self.assertTrue(incoming_message.is_read)
        self.assertFalse(own_message.is_read)

    def test_conversation_detail_other_user_forbidden(self):
        self.grant_permission('view_conversation')
        self.client.force_login(self.client_user)

        response = self.client.get(reverse('conversation-detail', kwargs={'pk': self.other_conversation.pk}))

        self.assertEqual(response.status_code, 404)


    def test_message_create_view_success(self):
        self.grant_permission('add_message')
        self.client.force_login(self.client_user)

        response = self.client.post(reverse('message-create', kwargs={'pk': self.conversation.pk}),{'content': 'Hello, expert!'})

        message = Message.objects.get(content='Hello, expert!')

        self.assertEqual(response.status_code, 302)
        self.assertEqual(message.sender, self.client_user.profile)
        self.assertEqual(message.conversation, self.conversation)

    def test_message_create_view_without_permission(self):
        self.client.force_login(self.client_user)

        response = self.client.post(reverse('message-create', kwargs={'pk': self.conversation.pk}),{'content': 'Hello!'})

        self.assertEqual(response.status_code, 403)
        self.assertFalse(Message.objects.filter(content='Hello!').exists())


    def test_message_edit_view_success(self):
        message = self.make_message(sender=self.client_user.profile)

        self.grant_permission('change_message')
        self.client.force_login(self.client_user)

        response = self.client.post(reverse('message-edit', kwargs={'pk': message.pk}),{'content': 'Updated message'})

        message.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(message.content, 'Updated message')

    def test_message_edit_view_other_sender_forbidden(self):
        message = self.make_message(sender=self.expert_user.profile)

        self.grant_permission('change_message')
        self.client.force_login(self.client_user)

        response = self.client.get(reverse('message-edit', kwargs={'pk': message.pk}))

        self.assertEqual(response.status_code, 404)


    def test_message_soft_delete_view_success(self):
        message = self.make_message(sender=self.client_user.profile)

        self.grant_permission('change_message')
        self.client.force_login(self.client_user)

        response = self.client.post(reverse('message-delete', kwargs={'pk': message.pk}))

        message.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertTrue(message.is_deleted)
        self.assertEqual(message.content, 'Message was deleted')

    def test_message_soft_delete_view_other_sender_forbidden(self):
        message = self.make_message(sender=self.expert_user.profile)

        self.grant_permission('change_message')
        self.client.force_login(self.client_user)

        response = self.client.post(reverse('message-delete', kwargs={'pk': message.pk}))

        self.assertEqual(response.status_code, 404)
        message.refresh_from_db()
        self.assertFalse(message.is_deleted)