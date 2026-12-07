from django.test import TestCase
from model_bakery import baker

from accounts.models import ProfileBaseUser
from communications.models import Conversation, Message


class ConversationModelTests(TestCase):
    def setUp(self):
        self.client_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.CL)
        self.expert_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.EX)
        self.conversation = baker.make(Conversation, client=self.client_user.profile, expert=self.expert_user.profile)

    def test_conversation_relations_and_timestamps(self):
        conversation = baker.make(
            Conversation,
            client=self.client_user.profile,expert=self.expert_user.profile)

        self.assertEqual(conversation.client, self.client_user.profile)
        self.assertEqual(conversation.expert, self.expert_user.profile)
        self.assertIsNotNone(conversation.created_at)
        self.assertIsNotNone(conversation.updated_at)

    def test_message_relations_and_default_values(self):
        message = baker.make(
            Message,
            conversation=self.conversation,
            sender=self.client_user.profile,
            content='Hello!'
        )

        self.assertEqual(message.conversation, self.conversation)
        self.assertEqual(message.sender, self.client_user.profile)
        self.assertFalse(message.is_read)
        self.assertFalse(message.is_deleted)
        self.assertIsNotNone(message.created_at)

    def test_message_status_update(self):
        message = baker.make(
            Message,
            conversation=self.conversation,
            sender=self.client_user.profile,
            content='Hello!'
        )

        message.is_read = True
        message.is_deleted = True
        message.save()

        message.refresh_from_db()

        self.assertTrue(message.is_read)
        self.assertTrue(message.is_deleted)