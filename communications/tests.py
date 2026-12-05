from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from communications.models import Conversation, Message


class InlineMessageComposerTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        Group.objects.get_or_create(name='Clients')
        Group.objects.get_or_create(name='Experts')
        user_model = get_user_model()
        cls.client_user = user_model.objects.create_user(
            email='client@example.com', password='test-password',
            first_name='Casey', last_name='Client', role='Customer',
        )
        cls.expert_user = user_model.objects.create_user(
            email='expert@example.com', password='test-password',
            first_name='Elliot', last_name='Expert', role='Professional',
        )
        cls.outsider_user = user_model.objects.create_user(
            email='outsider@example.com', password='test-password',
            first_name='Ollie', last_name='Outsider', role='Customer',
        )
        cls.conversation = Conversation.objects.create(
            client=cls.client_user.profile,
            expert=cls.expert_user.profile,
        )

    def test_composer_is_rendered_in_conversation_details(self):
        self.client.force_login(self.client_user)
        response = self.client.get(reverse('conversation-detail', args=[self.conversation.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'communication/details.html')
        self.assertContains(response, 'name="content"')
        self.assertContains(response, reverse('message-create', args=[self.conversation.pk]))

    def test_valid_message_posts_and_redirects_to_same_conversation(self):
        self.client.force_login(self.client_user)
        response = self.client.post(
            reverse('message-create', args=[self.conversation.pk]),
            {'content': 'Hello there'},
        )

        self.assertRedirects(response, reverse('conversation-detail', args=[self.conversation.pk]))
        message = Message.objects.get(conversation=self.conversation)
        self.assertEqual(message.content, 'Hello there')
        self.assertEqual(message.sender, self.client_user.profile)

    def test_invalid_message_renders_errors_in_conversation(self):
        self.client.force_login(self.client_user)
        existing_message = Message.objects.create(
            conversation=self.conversation,
            sender=self.expert_user.profile,
            content='Existing history',
        )
        response = self.client.post(
            reverse('message-create', args=[self.conversation.pk]),
            {'content': ''},
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'communication/details.html')
        self.assertTrue(response.context['form'].errors)
        self.assertContains(response, 'Existing history')
        self.assertEqual(list(response.context['messages']), [existing_message])
        self.assertEqual(Message.objects.count(), 1)

    def test_non_participant_cannot_open_or_post_to_conversation(self):
        self.client.force_login(self.outsider_user)
        detail_response = self.client.get(reverse('conversation-detail', args=[self.conversation.pk]))
        post_response = self.client.post(
            reverse('message-create', args=[self.conversation.pk]),
            {'content': 'Not allowed'},
        )

        self.assertEqual(detail_response.status_code, 404)
        self.assertEqual(post_response.status_code, 404)
        self.assertFalse(Message.objects.exists())

    def test_owner_can_edit_message_and_returns_to_conversation(self):
        message = Message.objects.create(
            conversation=self.conversation,
            sender=self.client_user.profile,
            content='Original message',
        )
        self.client.force_login(self.client_user)

        response = self.client.post(
            reverse('message-edit', args=[message.pk]),
            {'content': 'Updated message'},
        )

        self.assertRedirects(response, reverse('conversation-detail', args=[self.conversation.pk]))
        message.refresh_from_db()
        self.assertEqual(message.content, 'Updated message')
        self.assertFalse(message.is_deleted)

    def test_options_menu_is_only_rendered_for_owners_active_messages(self):
        own_message = Message.objects.create(
            conversation=self.conversation,
            sender=self.client_user.profile,
            content='My active message',
        )
        Message.objects.create(
            conversation=self.conversation,
            sender=self.expert_user.profile,
            content='Their active message',
        )
        self.client.force_login(self.client_user)

        response = self.client.get(reverse('conversation-detail', args=[self.conversation.pk]))
        page = response.content.decode()

        self.assertEqual(page.count('class="message-menu"'), 1)
        self.assertContains(response, reverse('message-edit', args=[own_message.pk]))
        self.assertContains(response, reverse('message-delete', args=[own_message.pk]))
        self.assertContains(response, 'Edit message')
        self.assertContains(response, 'Delete message')
        self.assertContains(response, 'csrfmiddlewaretoken')

    def test_other_participant_cannot_edit_or_delete_message(self):
        message = Message.objects.create(
            conversation=self.conversation,
            sender=self.client_user.profile,
            content='Private ownership check',
        )
        self.client.force_login(self.expert_user)

        edit_response = self.client.get(reverse('message-edit', args=[message.pk]))
        delete_response = self.client.post(reverse('message-delete', args=[message.pk]))

        self.assertEqual(edit_response.status_code, 404)
        self.assertEqual(delete_response.status_code, 404)
        message.refresh_from_db()
        self.assertEqual(message.content, 'Private ownership check')
        self.assertFalse(message.is_deleted)

    def test_soft_delete_preserves_message_and_timestamp_for_both_participants(self):
        message = Message.objects.create(
            conversation=self.conversation,
            sender=self.client_user.profile,
            content='Original content must disappear',
        )
        created_at = message.created_at
        self.client.force_login(self.client_user)

        response = self.client.post(reverse('message-delete', args=[message.pk]))

        self.assertRedirects(response, reverse('conversation-detail', args=[self.conversation.pk]))
        message.refresh_from_db()
        self.assertEqual(message.content, 'Message was deleted')
        self.assertTrue(message.is_deleted)
        self.assertEqual(message.created_at, created_at)
        self.assertEqual(Message.objects.filter(pk=message.pk).count(), 1)

        self.assertEqual(self.client.get(reverse('message-edit', args=[message.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('message-delete', args=[message.pk])).status_code, 404)
        for participant in (self.client_user, self.expert_user):
            self.client.force_login(participant)
            detail = self.client.get(reverse('conversation-detail', args=[self.conversation.pk]))
            self.assertContains(detail, 'Message was deleted')
            self.assertNotContains(detail, 'Original content must disappear')
            self.assertNotContains(detail, reverse('message-edit', args=[message.pk]))
            self.assertNotContains(detail, reverse('message-delete', args=[message.pk]))

    def test_delete_is_post_only(self):
        message = Message.objects.create(
            conversation=self.conversation,
            sender=self.client_user.profile,
            content='Keep this message',
        )
        self.client.force_login(self.client_user)

        response = self.client.get(reverse('message-delete', args=[message.pk]))

        self.assertEqual(response.status_code, 405)
        message.refresh_from_db()
        self.assertFalse(message.is_deleted)
