from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from model_bakery import baker

from accounts.models import ProfileBaseUser
from experts.models import ExpertsListing
from reviews.models import Review


class ReviewModelsTests(TestCase):
    def setUp(self):
        self.author_user = baker.make(ProfileBaseUser)
        self.expert_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.EX)

        self.expert_listing = baker.make( ExpertsListing,profile=self.expert_user.profile)
        self.review = baker.make(Review,author=self.author_user.profile,experts_listing=self.expert_listing)

    def test_review_default_is_flagged_false(self):
        self.assertFalse(self.review.is_flagged)

    def test_review_rating_min_value__success(self):
        self.review.rating = 0

        self.assertIsNone(self.review.full_clean())

    def test_review_rating_max_value__success(self):
        self.review.rating = 6

        self.assertIsNone(self.review.full_clean())

    def test_review_rating_over_max_value__failed(self):
        self.review.rating = 7

        with self.assertRaises(ValidationError):
            self.review.full_clean()

    def test_review_rating_under_min_value__failed(self):
        self.review.rating = -1

        with self.assertRaises(ValidationError):
            self.review.full_clean()

    def test_review_title_unique__failed(self):
        second_review = baker.prepare(
            Review,
            title=self.review.title,
            author=self.author_user.profile,
            experts_listing=self.expert_listing
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                second_review.save()

    def test_review_title_max_length__failed(self):
        self.review.title = 'a' * 51

        with self.assertRaises(ValidationError):
            self.review.full_clean()