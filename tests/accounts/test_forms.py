from django.test import TestCase
from model_bakery import baker

from accounts.forms import RegistrationProfileForm, ProfileDeleteForm, ProfileBaseUserDeleteForm, EditProfileForm
from accounts.models import ProfileBaseUser


class ProfileFormsTests(TestCase):
    def setUp(self):
        self.existing_user = baker.make(ProfileBaseUser)
        self.prepared_user = baker.prepare(ProfileBaseUser)

        self.valid_data = {
            'email': self.prepared_user.email,
            'first_name': self.prepared_user.first_name,
            'last_name': self.prepared_user.last_name,
            'role': ProfileBaseUser.RoleChoice.CL,
            'password': 'StrongPassword!2026',
        }

    def test_registration_form_valid_data__success(self):
        form = RegistrationProfileForm(data=self.valid_data)
        self.assertTrue(form.is_valid())

    def test_registration_form_email_normalization(self):
        data = self.valid_data.copy()
        data['email'] = 'NEWUSER@EXAMPLE.COM'

        form = RegistrationProfileForm(data=data)

        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data['email'], 'newuser@example.com')

    def test_registration_form_duplicate_email__failed(self):
        data = self.valid_data.copy()
        data['email'] = self.existing_user.email.upper()

        form = RegistrationProfileForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_registration_form_first_name_whitespace__failed(self):
        data = self.valid_data.copy()
        data['first_name'] = '   '

        form = RegistrationProfileForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn('first_name', form.errors)

    def test_registration_form_last_name_whitespace__failed(self):
        data = self.valid_data.copy()
        data['last_name'] = '   '

        form = RegistrationProfileForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn('last_name', form.errors)

    def test_registration_form_first_name_min_length__failed(self):
        data = self.valid_data.copy()
        data['first_name'] = 'A'

        form = RegistrationProfileForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn('first_name', form.errors)

    def test_registration_form_last_name_min_length__failed(self):
        data = self.valid_data.copy()
        data['last_name'] = 'A'

        form = RegistrationProfileForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn('last_name', form.errors)
class EditProfileFormTests(TestCase):

    def setUp(self):
        self.user = baker.make(ProfileBaseUser)
        self.profile = self.user.profile

        self.valid_data = {
            'age': 25,
            'phone_number': '0881234567',
            'bio': 'Python backend developer.',
            'city': 'Sofia',
        }

    def test_edit_profile_form_valid_data__success(self):
        form = EditProfileForm(data=self.valid_data,instance=self.profile)

        self.assertTrue(form.is_valid())

    def test_edit_profile_form_invalid_phone_number__failed(self):
        data = self.valid_data.copy()
        data['phone_number'] = '088ABC123'

        form = EditProfileForm(data=data, instance=self.profile)

        self.assertFalse(form.is_valid())
        self.assertIn('phone_number', form.errors)

    def test_edit_profile_form_empty_phone_number__success(self):
        data = self.valid_data.copy()
        data['phone_number'] = ''

        form = EditProfileForm(data=data, instance=self.profile)

        self.assertTrue(form.is_valid())

    def test_edit_profile_form_duplicate_phone_number__failed(self):
        self.profile.phone_number = '0881234567'
        self.profile.save()

        second_user = baker.make(ProfileBaseUser)

        data = self.valid_data.copy()

        form = EditProfileForm(data=data,instance=second_user.profile)

        self.assertFalse(form.is_valid())
        self.assertIn('phone_number', form.errors)

    def test_edit_profile_form_age_under_minimum__failed(self):
        data = self.valid_data.copy()
        data['age'] = 17

        form = EditProfileForm(data=data, instance=self.profile)

        self.assertFalse(form.is_valid())
        self.assertIn('age', form.errors)

    def test_edit_profile_form_age_over_maximum__failed(self):
        data = self.valid_data.copy()
        data['age'] = 111

        form = EditProfileForm(data=data, instance=self.profile)

        self.assertFalse(form.is_valid())
        self.assertIn('age', form.errors)

    def test_edit_profile_form_bio_over_max_length__failed(self):
        data = self.valid_data.copy()
        data['bio'] = 'a' * 301

        form = EditProfileForm(data=data, instance=self.profile)

        self.assertFalse(form.is_valid())
        self.assertIn('bio', form.errors)

    def test_edit_profile_form_city_over_max_length__failed(self):
        data = self.valid_data.copy()
        data['city'] = 'a' * 21

        form = EditProfileForm(data=data, instance=self.profile)

        self.assertFalse(form.is_valid())
        self.assertIn('city', form.errors)

    def test_edit_profile_form_user_field_excluded(self):
        form = EditProfileForm(instance=self.profile)

        self.assertNotIn('user', form.fields)


class DeleteProfileFormsTests(TestCase):

    def setUp(self):
        self.user = baker.make(ProfileBaseUser)
        self.profile = self.user.profile

    def test_profile_delete_form_fields_disabled(self):
        form = ProfileDeleteForm(instance=self.profile)

        self.assertTrue(all(field.disabled for field in form.fields.values()))

    def test_profile_base_user_delete_form_fields_disabled(self):
        form = ProfileBaseUserDeleteForm(instance=self.user)

        self.assertTrue(all(field.disabled for field in form.fields.values()))

    def test_profile_base_user_delete_form_prevents_data_tampering(self):
        data = {
            'email': 'attacker@example.com',
            'first_name': 'Changed',
            'last_name': 'Changed',
            'role': ProfileBaseUser.RoleChoice.EX,
        }

        form = ProfileBaseUserDeleteForm(data=data,instance=self.user)

        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data['email'], self.user.email)
        self.assertEqual(form.cleaned_data['first_name'], self.user.first_name)
        self.assertEqual(form.cleaned_data['last_name'], self.user.last_name)
        self.assertEqual(form.cleaned_data['role'], self.user.role)