from unittest.mock import patch

from django.test import TestCase
from model_bakery import baker
from django.urls import reverse
from accounts.models import ProfileBaseUser


class RegistrationViewTest(TestCase):
    def setUp(self):
        self.client_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.CL)
        self.expert_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.EX)

        self.valid_data = {
            'email': 'new.customer@example.com',
            'first_name': 'Alexander',
            'last_name': 'Petrov',
            'role': ProfileBaseUser.RoleChoice.CL,
            'password': 'StrongPassword!2026',
        }


    def test_registration_valid_data__success_register_user(self):
        response = self.client.post(reverse('register'), self.valid_data)

        self.assertEqual(response.status_code, 302)

        user = ProfileBaseUser.objects.get(email=self.valid_data['email'])
        self.assertTrue(user.check_password(self.valid_data['password']))
        self.assertTrue(hasattr(user, 'profile'))
        self.assertTrue(user.groups.filter(name='Clients').exists())

    def test_registration_invalid_data__failed_register_user(self):
        data = self.valid_data.copy()
        data['email'] = self.client_user.email

        response = self.client.post(reverse('register'), data)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].has_error('email'))
        self.assertEqual(ProfileBaseUser.objects.count(), 2)

    def test_registration_valid_data__enqueue_welcome_email(self):
        with patch('accounts.views.enqueue_welcome_email') as mock_email:
            with self.captureOnCommitCallbacks(execute=True):
                response = self.client.post(reverse('register'), self.valid_data)

            user = ProfileBaseUser.objects.get(email=self.valid_data['email'])

            self.assertEqual(response.status_code, 302)
            mock_email.assert_called_once_with(user_id=user.pk)