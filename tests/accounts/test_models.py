import secrets
from asyncio import base_events

from django.core.exceptions import ValidationError
from django.db import IntegrityError
from model_bakery import baker
from django.test import TestCase
from accounts.models import ProfileBaseUser, Profile


class ProfileModelsTests(TestCase):
    def setUp(self):
        self.base_user = baker.make(ProfileBaseUser)

    def test_profile_signal_creates_profile__success(self):
        self.assertIsNotNone(self.base_user.profile.pk)
        self.assertTrue(ProfileBaseUser.objects.filter(profile=self.base_user.profile).exists())


    def test_profile_base_user_default_values__is_staff_and_is_superuser(self):
        self.assertFalse(self.base_user.is_staff)
        self.assertFalse(self.base_user.is_superuser)

    def test_profile_base_user_unique_email__fail(self):
        second_user = baker.prepare(ProfileBaseUser,email=self.base_user.email)
        with self.assertRaises(IntegrityError):
            second_user.save()

    def test_required_fields_base_user__failed_empty_values(self):
        with self.assertRaises(ValidationError):
            second_user = baker.prepare(ProfileBaseUser, email=None,first_name=None,last_name=None)
            second_user.full_clean()

    def test_profile_base_user_role_choices__valid_role(self):
        self.assertCountEqual(ProfileBaseUser.RoleChoice.values,
                              ['Customer', 'Professional'])


    def test_profile_age_invalid_value__failed_over_age(self):
        second_user = self.base_user.profile
        second_user.age=111
        with self.assertRaisesMessage(ValidationError, 'Ensure this value is less than or equal to 110.'):
            second_user.full_clean()


    def test_profile_age_invalid_value__failed_under_age(self):
        second_user = self.base_user.profile
        second_user.age = 17
        with self.assertRaisesMessage(ValidationError, 'Ensure this value is greater than or equal to 18.'):
            second_user.full_clean()

    def test_profile_age_valid_value__success_min_age(self):
        second_user = self.base_user.profile
        second_user.age = 18
        self.assertIsNone(second_user.full_clean())

    def test_profile_age_valid_value__success_max_age(self):
        second_user = self.base_user.profile
        second_user.age = 110
        self.assertIsNone(second_user.full_clean())

    def test_profile_phone_number_unique__failed(self):
        second_user = baker.make(ProfileBaseUser)
        self.base_user.profile.phone_number = '088'
        self.base_user.profile.save()
        second_user.profile.phone_number = self.base_user.profile.phone_number
        with self.assertRaises(IntegrityError):
            second_user.profile.save()

    def test_profile_phone_number_length__failed_over_allowed(self):
        self.base_user.profile.phone_number = '0'*21
        with self.assertRaises(ValidationError):
            self.base_user.profile.full_clean()

    def test_profile_city_length__failed_over_allowed(self):
        self.base_user.profile.city ='a'*21
        with self.assertRaises(ValidationError):
            self.base_user.profile.full_clean()

    