from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core import mail
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from django.test import override_settings

from experts.models import ExpertsListing
from reviews.models import Review


class HomeDiscoverySectionsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        Group.objects.get_or_create(name='Clients')
        Group.objects.get_or_create(name='Experts')
        user_model = get_user_model()
        cls.client_user = user_model.objects.create_user(
            email='home-client@example.com', password='test-password',
            first_name='Taylor', last_name='Reviewer', role='Customer',
        )
        cls.experts = []
        for index in range(8):
            user = user_model.objects.create_user(
                email=f'home-expert-{index}@example.com', password='test-password',
                first_name=f'Expert{index}', last_name='Professional', role='Professional',
            )
            listing = ExpertsListing.objects.create(
                profile=user.profile,
                title=f'Professional service {index}',
                description='A professional service description.',
                experience_years=5,
                consultation_price='125.00',
                city='Kyiv',
                proof_of_education='proof.pdf',
            )
            cls.experts.append(listing)

        cls._add_review(0, 'Highest average', 6)
        cls._add_review(1, 'Second average', 5)
        cls._add_review(1, 'Second average additional', 5)
        cls._add_review(1, 'Flagged rating ignored', 0, is_flagged=True)
        cls._add_review(2, 'Third average', 5)
        cls._add_review(3, 'Fourth average', 3)
        cls._add_review(4, 'Fifth average', 2)
        cls._add_review(5, 'Outside the top five', 1)
        cls._add_review(6, 'Flagged only', 6, is_flagged=True)

        cls.latest_reviews = []
        for index in range(7):
            cls.latest_reviews.append(cls._add_review(
                0, f'Latest valid review {index}', 6,
                created_at=timezone.now() - timedelta(days=7 - index),
            ))
        cls.flagged_latest = cls._add_review(
            0, 'Flagged latest review', 0, is_flagged=True,
            created_at=timezone.now() + timedelta(days=1),
        )

    @classmethod
    def _add_review(cls, expert_index, title, rating, is_flagged=False, created_at=None):
        review = Review.objects.create(
            title=title,
            content=f'Feedback for {title}.',
            author=cls.client_user.profile,
            rating=rating,
            experts_listing=cls.experts[expert_index],
            is_flagged=is_flagged,
        )
        if created_at is not None:
            Review.objects.filter(pk=review.pk).update(created_at=created_at)
            review.created_at = created_at
        return review

    def test_home_shows_five_best_valid_review_averages(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        top_experts = list(response.context['top_experts'])
        self.assertEqual(len(top_experts), 5)
        self.assertEqual(
            [expert.pk for expert in top_experts],
            [self.experts[index].pk for index in (0, 1, 2, 3, 4)],
        )
        self.assertEqual(top_experts[1].average_rating, 5)
        self.assertEqual(top_experts[1].review_count, 2)
        self.assertNotIn(self.experts[6].pk, [expert.pk for expert in top_experts])
        self.assertContains(response, reverse('expert-details', args=[self.experts[0].pk]))

    def test_home_shows_five_newest_non_flagged_reviews(self):
        response = self.client.get(reverse('home'))

        latest_reviews = list(response.context['latest_reviews'])
        expected = list(
            Review.objects.filter(is_flagged=False).order_by('-created_at', '-pk')[:5]
        )
        self.assertEqual(len(latest_reviews), 5)
        self.assertEqual([review.pk for review in latest_reviews], [review.pk for review in expected])
        self.assertNotIn(self.flagged_latest.pk, [review.pk for review in latest_reviews])
        self.assertContains(response, reverse('expert-details', args=[self.experts[0].pk]))


class ProjectInformationPageTests(TestCase):
    def test_about_and_contact_navigation_links_and_active_states(self):
        about = self.client.get(reverse('about'))
        contact = self.client.get(reverse('contact'))

        self.assertEqual(about.status_code, 200)
        self.assertEqual(contact.status_code, 200)
        self.assertContains(about, 'Built with Purpose.')
        self.assertContains(about, 'Developed Independently.')
        self.assertContains(about, 'Independent Software Developer')
        self.assertContains(about, 'href="/about/" aria-current="page"')
        self.assertContains(contact, 'Have a Question')
        self.assertContains(contact, 'href="/contact/" aria-current="page"')
        self.assertContains(contact, 'github.com/borislav-iliev08/HyperVerdict')

    @override_settings(CONTACT_EMAIL='')
    def test_contact_form_is_hidden_until_recipient_is_configured(self):
        response = self.client.get(reverse('contact'))

        self.assertFalse(response.context['contact_form_available'])
        self.assertContains(response, 'Email form is not configured here yet.')
        self.assertContains(response, 'HyperVerdict repository')

    @override_settings(
        CONTACT_EMAIL='contact@example.test',
        DEFAULT_FROM_EMAIL='site@example.test',
        EMAIL_HOST='smtp.example.test',
        EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    )
    def test_contact_form_validates_and_sends_to_configured_recipient(self):
        invalid_response = self.client.post(reverse('contact'), {
            'name': 'Alex Example',
            'email': 'not-an-email',
            'subject': 'Project question',
            'message': 'I would like to know more about the project.',
        })
        self.assertEqual(invalid_response.status_code, 200)
        self.assertTrue(invalid_response.context['form'].errors)
        self.assertEqual(len(mail.outbox), 0)

        response = self.client.post(reverse('contact'), {
            'name': 'Alex Example',
            'email': 'alex@example.test',
            'subject': 'Project question',
            'message': 'I would like to know more about the project.',
        }, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['contact@example.test'])
        self.assertEqual(mail.outbox[0].reply_to, ['alex@example.test'])
        self.assertContains(response, 'Your message has been sent')
