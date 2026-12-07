from django.test import TestCase
from model_bakery import baker

from accounts.models import ProfileBaseUser
from experts.models import ExpertsListing
from reviews.forms import ReviewCreateForm, ReviewDeleteForm
from reviews.models import Review


class ReviewFormsTests(TestCase):
    def setUp(self):
        self.author_user = baker.make(ProfileBaseUser)
        self.expert_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.EX)

        self.expert_listing = baker.make(ExpertsListing,profile=self.expert_user.profile)

        self.review = baker.make(Review,author=self.author_user.profile,experts_listing=self.expert_listing,rating=5)

        self.valid_data = {
            'title': f'Helpful review {self.review.pk}',
            'content': 'The professional provided excellent service.',
            'rating': 5,
        }

    def test_review_create_form_valid_data__success(self):
        form = ReviewCreateForm(data=self.valid_data)
        self.assertTrue(form.is_valid(), form.errors)

    def test_review_title_validation__fail_under_3_chars(self):
        self.valid_data['title']='aa'
        form = ReviewCreateForm(data=self.valid_data)

        self.assertFalse(form.is_valid())

    def test_review_title_validation__fail_over_50_chars(self):
        self.valid_data['title'] = 'a'*51
        form = ReviewCreateForm(data=self.valid_data)

        self.assertFalse(form.is_valid())

    def test_review_content_validation__fail_under_10_chars(self):
        self.valid_data['content'] = 'a'*9
        form = ReviewCreateForm(data=self.valid_data)

        self.assertFalse(form.is_valid())

    def test_review_content_validation__fail_over_250_chars(self):
        self.valid_data['content'] = 'a'*251
        form = ReviewCreateForm(data=self.valid_data)

        self.assertFalse(form.is_valid())

    def test_review_content_contains_bad_words__flagged(self):
        self.valid_data['content'] = 'idiot bitch'
        form = ReviewCreateForm(data=self.valid_data)
        self.assertTrue(form.is_valid())

        self.assertTrue(form.instance.is_flagged)

    def test_review_content_without_bad_words__not_flagged(self):
        self.valid_data['content'] = 'aaaaaaaaaa'
        form = ReviewCreateForm(data=self.valid_data)
        self.assertTrue(form.is_valid())
        self.assertFalse(form.instance.is_flagged)

    def test_review_delete_form_fields_disabled(self):
        form = ReviewDeleteForm(instance=self.review)

        self.assertTrue(all(field.disabled for field in form.fields.values()))

    def test_review_delete_form_prevents_data_tampering(self):
        data = {
            'title': 'Changed title',
            'content': 'Changed review content',
            'rating': 1,
        }

        form = ReviewDeleteForm(data=data, instance=self.review)

        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data['title'], self.review.title)
        self.assertEqual(form.cleaned_data['content'], self.review.content)
        self.assertEqual(form.cleaned_data['rating'], self.review.rating)