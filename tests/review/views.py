from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

from accounts.models import ProfileBaseUser
from experts.models import ExpertsListing
from reviews.models import Review


class ReviewViewsTests(TestCase):

    def setUp(self):
        self.client_user = baker.make(ProfileBaseUser)
        self.expert_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.EX)

        self.expert_listing = baker.make(ExpertsListing,profile=self.expert_user.profile)

        self.review = baker.make(
            Review,
            author=self.client_user.profile,
            experts_listing=self.expert_listing,
            title='Excellent professional',
            content='The professional provided excellent service.',
            rating=5)

    def test_review_list_public_access__success(self):
        response = self.client.get(reverse('review-list'))

        self.assertEqual(response.status_code, 200)
        self.assertIn(self.review, response.context['review_list'])


    def test_review_list_search_by_title__success(self):
        response = self.client.get(reverse('review-list'),{'q': 'Excellent'})

        self.assertEqual(response.status_code, 200)
        self.assertIn(self.review, response.context['review_list'])

    def test_review_list_flagged_filter__success(self):
        flagged_review = baker.make(
            Review,
            author=self.client_user.profile,
            experts_listing=self.expert_listing,
            rating=5,
            is_flagged=True
        )

        response = self.client.get(reverse('review-list'),{'flagged': 'flagged'})

        self.assertEqual(response.status_code, 200)
        self.assertIn(flagged_review, response.context['review_list'])
        self.assertNotIn(self.review, response.context['review_list'])

    def test_review_details_with_permission__success(self):
        self.client.force_login(self.client_user)

        response = self.client.get(reverse('review-details', kwargs={'pk': self.review.pk}))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['review'], self.review)

    def test_review_details_without_permission__forbidden(self):
        self.client_user.groups.clear()
        self.client.force_login(self.client_user)

        response = self.client.get(reverse('review-details', kwargs={'pk': self.review.pk}))

        self.assertEqual(response.status_code, 403)


    def test_review_create_valid_data__success(self):
        self.client.force_login(self.client_user)

        session = self.client.session
        session['review_listing_pk'] = self.expert_listing.pk
        session.save()

        data = {
            'title': 'Very helpful professional',
            'content': 'The professional was extremely helpful.',
            'rating': 6,
        }

        response = self.client.post(reverse('review-create', kwargs={'pk': self.expert_listing.pk}),data)

        created_review = Review.objects.get(title=data['title'])

        self.assertEqual(response.status_code, 302)
        self.assertEqual(created_review.author, self.client_user.profile)
        self.assertEqual(created_review.experts_listing, self.expert_listing)
        self.assertNotIn('review_listing_pk', self.client.session)

    def test_review_create_invalid_data__failed(self):
        self.client.force_login(self.client_user)

        session = self.client.session
        session['review_listing_pk'] = self.expert_listing.pk
        session.save()

        data = {
            'title': 'aa',
            'content': 'The professional was extremely helpful.',
            'rating': 5,
        }

        response = self.client.post(reverse('review-create', kwargs={'pk': self.expert_listing.pk}),data)

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['form'].is_valid())

    def test_review_create_without_session__forbidden(self):
        self.client.raise_request_exception = False
        self.client.force_login(self.client_user)

        response = self.client.post(
            reverse('review-create', kwargs={'pk': self.expert_listing.pk}),
            {
                'title': 'Another review',
                'content': 'The professional was extremely helpful.',
                'rating': 5,
            }
        )

        self.assertEqual(response.status_code, 403)

    def test_review_edit_own_review__success(self):
        self.client.force_login(self.client_user)

        data = {
            'title': 'Updated professional review',
            'content': 'The professional provided outstanding service.',
            'rating': 6,
        }

        response = self.client.post(reverse('review-edit', kwargs={'pk': self.review.pk}),data)

        self.review.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.review.title, data['title'])
        self.assertEqual(self.review.rating, 6)

    def test_review_edit_other_user_review__not_found(self):
        other_client = baker.make(ProfileBaseUser)

        other_review = baker.make(
            Review,
            author=other_client.profile,
            experts_listing=self.expert_listing,
            rating=5)

        self.client.force_login(self.client_user)

        response = self.client.get(reverse('review-edit', kwargs={'pk': other_review.pk}))

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Review.objects.filter(pk=other_review.pk).exists())

    def test_review_edit_without_permission__forbidden(self):
        self.client_user.groups.clear()
        self.client.force_login(self.client_user)


        response = self.client.get(reverse('review-edit', kwargs={'pk': self.review.pk}))

        self.assertEqual(response.status_code,403)

    def test_review_delete_own_review__success(self):
        self.client.force_login(self.client_user)
        response=self.client.post(reverse('review-delete', kwargs={'pk': self.review.pk}))

        self.assertFalse(Review.objects.filter(pk=self.review.pk).exists())

    def test_review_delete_other_user_review__not_found(self):
        other_client = baker.make(ProfileBaseUser)
        other_review = baker.make(
            Review,
            author=other_client.profile,
            experts_listing=self.expert_listing,
            rating=5)
        self.client.force_login(self.client_user)
        response = self.client.post(reverse('review-delete', kwargs={'pk': other_review.pk}))

        self.assertEqual(response.status_code,404)
        self.assertTrue(Review.objects.filter(pk=other_review.pk).exists())

    def test_review_delete_without_permission__forbidden(self):
        self.client_user.groups.clear()
        self.client.force_login(self.client_user)

        response = self.client.get(reverse('review-delete', kwargs={'pk': self.review.pk}))

        self.assertEqual(response.status_code, 403)
        self.assertTrue(Review.objects.filter(pk=self.review.pk).exists())
