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

    def test_login_valid_credentials__success(self):
        user = baker.make(ProfileBaseUser, email=self.valid_data['email'])
        user.set_password(self.valid_data['password'])
        user.save()
        response=self.client.post(reverse('login'),{'username':self.valid_data['email'],'password':self.valid_data['password']},follow=False)


        self.assertEqual(response.status_code,302)
        self.assertTrue(response.wsgi_request.user.is_authenticated)


    def test_login_invalid_credentials__failed(self):
        user = baker.make(ProfileBaseUser, email=self.valid_data['email'])
        user.set_password(self.valid_data['password'])
        user.save()
        response=self.client.post(reverse('login'),{'username':self.valid_data['email'],'password':'aaaa'},follow=False)

        self.assertEqual(response.status_code,200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_logout_authenticated_user__success(self):
        self.client.force_login(user=self.client_user)

        response = self.client.post(reverse('logout'))

        self.assertEqual(response.status_code,302)
        self.assertFalse(response.wsgi_request.user.is_authenticated)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_profile_details_other_user__permission_granted(self):
        self.client.force_login(self.client_user)

        response = self.client.get(reverse('profile', kwargs={'pk': self.expert_user.profile.pk}))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['profile'], self.expert_user.profile)

    def test_profile_details_without_permission__forbidden(self):
        self.client_user.groups.clear()
        self.client.force_login(self.client_user)

        response=self.client.get(reverse('profile',kwargs= {'pk':self.expert_user.profile.pk}))

        self.assertEqual(response.status_code,403)

    def test_profile_update_own_profile__success(self):
        self.client.force_login(self.client_user)

        response= self.client.post(reverse('edit',kwargs={'pk':self.client_user.profile.pk}),{'age':23})
        self.client_user.profile.refresh_from_db()
        self.assertEqual(self.client_user.profile.age,23)
        self.assertEqual(response.status_code,302)



    def test_profile_update_other_user_profile__not_found(self):
        self.client.force_login(self.client_user)

        response = self.client.get(reverse('edit', kwargs={'pk': self.expert_user.profile.pk}))

        self.assertEqual(response.status_code, 404)

    def test_profile_update_without_permission__forbidden(self):
        self.client_user.groups.clear()
        self.client.force_login(self.client_user)

        response = self.client.get(reverse('edit', kwargs={'pk': self.client_user.profile.pk}))

        self.assertEqual(response.status_code, 403)
    def test_profile_delete_own_account__success(self):
        self.client.force_login(self.client_user)

        response= self.client.post(reverse('delete',kwargs={'pk':self.client_user.profile.pk}))

        self.assertFalse(ProfileBaseUser.objects.filter(pk=self.client_user.pk).exists())
        self.assertEqual(response.status_code,302)

    def test_profile_delete_other_user_account__forbidden(self):
        self.client.force_login(self.client_user)

        response = self.client.post(reverse('delete', kwargs={'pk': self.expert_user.profile.pk}))

        self.assertEqual(response.status_code, 404)
        self.assertTrue(ProfileBaseUser.objects.filter(pk=self.expert_user.pk).exists())


    def test_profile_delete_without_permission__forbidden(self):
        self.client_user.groups.clear()
        self.client.force_login(self.client_user)

        response = self.client.get(reverse('delete', kwargs={'pk': self.client_user.profile.pk}))

        self.assertEqual(response.status_code, 403)