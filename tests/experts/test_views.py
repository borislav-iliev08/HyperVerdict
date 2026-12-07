from unittest.mock import patch

from django.contrib.auth.models import Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

from accounts.models import ProfileBaseUser
from experts.models import ExpertsListing, Specializations
from reviews.models import Review


class ExpertsViewsTests(TestCase):

    def setUp(self):
        self.expert_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.EX)
        self.expert_user.groups.clear()

        self.specialization = baker.make(Specializations,category='Programming')

        self.valid_data = {
            'title': 'Python Developer',
            'description': 'Professional Python development services.',
            'specialization': [self.specialization.pk],
            'experience_years': 5,
            'consultation_price': '50.00',
            'city': 'Sofia',}

        self.list_url = reverse('listing')
        self.create_url = reverse('expert-create')

    def grant_permission(self, codename):
        permission = Permission.objects.get(content_type__app_label='experts',codename=codename)
        self.expert_user.user_permissions.add(permission)

    def make_listing(self, user=None, **kwargs):
        listing_data = {
            'profile': (user or self.expert_user).profile,
            'experience_years': 5,
            'consultation_price': '50.00',
            'proof_of_education': SimpleUploadedFile(
                'proof.pdf',
                b'%PDF-1.4\n1 0 obj\n<<>>\nendobj\n%%EOF',
                content_type='application/pdf')}
        listing_data.update(kwargs)

        listing = baker.make(ExpertsListing, **listing_data)
        listing.specialization.add(self.specialization)

        self.addCleanup(listing.proof_of_education.delete,save=False)

        return listing


    def test_listing_list_view_success(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'experts/listing.html')

    def test_listing_list_search_by_title(self):
        listing = self.make_listing(title='UniquePythonExpert')

        response = self.client.get(self.list_url,{'q': 'UniquePythonExpert'})

        self.assertIn(listing, response.context['experts_listing'])

    def test_listing_list_filter_by_category(self):
        listing = self.make_listing(title='Legal Expert')

        legal_specialization = baker.make(Specializations,category='Legal')
        listing.specialization.clear()
        listing.specialization.add(legal_specialization)

        other_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.EX)
        other_listing = self.make_listing(user=other_user,title='Programming Expert')

        response = self.client.get(self.list_url,{'category': 'Legal'})

        results = list(response.context['experts_listing'])

        self.assertIn(listing, results)
        self.assertNotIn(other_listing, results)

    def test_listing_list_annotations_and_latest_reviews(self):
        listing = self.make_listing()

        for index in range(1, 7):
            baker.make(
                Review,
                author=self.expert_user.profile,
                experts_listing=listing,
                title=f'Unique review {index}',
                rating=index
            )

        response = self.client.get(self.list_url)

        result = next(item for item in response.context['experts_listing']if item.pk == listing.pk)

        self.assertEqual(result.review_count, 6)
        self.assertEqual(result.average_rating, 3.5)
        self.assertEqual(len(result.latest_reviews), 5)


    def test_listing_create_view_success(self):
        self.grant_permission('add_expertslisting')
        self.client.force_login(self.expert_user)

        data = self.valid_data.copy()
        data['proof_of_education'] = SimpleUploadedFile(
            'new-proof.pdf',
            b'%PDF-1.4\n1 0 obj\n<<>>\nendobj\n%%EOF',
            content_type='application/pdf'
        )

        with patch('experts.views.enqueue_listing_email') as mock_email:
            with self.captureOnCommitCallbacks(execute=True):
                response = self.client.post(self.create_url,data)

            listing = ExpertsListing.objects.get(profile=self.expert_user.profile)

            self.addCleanup(listing.proof_of_education.delete, save=False)

            self.assertEqual(response.status_code, 302)
            self.assertEqual(listing.title, self.valid_data['title'])
            self.assertTrue(listing.specialization.filter( pk=self.specialization.pk).exists())
            mock_email.assert_called_once_with(listing_id=listing.pk)

    def test_listing_create_view_without_permission(self):
        self.client.force_login(self.expert_user)

        response = self.client.post(self.create_url,self.valid_data)

        self.assertEqual(response.status_code, 403)
        self.assertFalse(ExpertsListing.objects.filter(profile=self.expert_user.profile).exists())


    def test_listing_update_view_success(self):
        listing = self.make_listing()
        self.grant_permission('change_expertslisting')
        self.client.force_login(self.expert_user)

        data = {
            'description': 'Updated professional Python development services.',
            'specialization': [self.specialization.pk],
            'experience_years': 8,
            'consultation_price': '75.00',
            'city': 'Plovdiv',}

        response = self.client.post(reverse('expert-edit', kwargs={'pk': listing.pk}),data)

        listing.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(listing.description, data['description'])
        self.assertEqual(listing.experience_years, 8)
        self.assertEqual(listing.city, 'Plovdiv')

    def test_listing_update_view_other_user_listing__failed(self):
        other_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.EX)
        listing = self.make_listing(user=other_user)

        self.grant_permission('change_expertslisting')
        self.client.force_login(self.expert_user)

        response = self.client.get(reverse('expert-edit', kwargs={'pk': listing.pk}))

        self.assertEqual(response.status_code, 404)

    def test_listing_update_view_without_permission(self):
        listing = self.make_listing()
        self.client.force_login(self.expert_user)

        response = self.client.get(reverse('expert-edit', kwargs={'pk': listing.pk}))

        self.assertEqual(response.status_code, 403)


    def test_listing_delete_view_success(self):
        listing = self.make_listing()
        self.grant_permission('delete_expertslisting')
        self.client.force_login(self.expert_user)

        response = self.client.post(reverse('expert-delete', kwargs={'pk': listing.pk}))

        self.assertEqual(response.status_code, 302)
        self.assertFalse(ExpertsListing.objects.filter(pk=listing.pk).exists())

    def test_listing_delete_view_other_user_listing__failed(self):
        other_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.EX)
        listing = self.make_listing(user=other_user)

        self.grant_permission('delete_expertslisting')
        self.client.force_login(self.expert_user)

        response = self.client.post(reverse('expert-delete', kwargs={'pk': listing.pk}))

        self.assertEqual(response.status_code, 404)
        self.assertTrue(ExpertsListing.objects.filter(pk=listing.pk).exists())


    def test_listing_detail_view_success_and_session(self):
        listing = self.make_listing()
        self.grant_permission('view_expertslisting')
        self.client.force_login(self.expert_user)

        response = self.client.get(reverse('expert-details', kwargs={'pk': listing.pk}))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.session['review_listing_pk'],listing.pk)

    def test_listing_detail_view_without_permission(self):
        listing = self.make_listing()
        self.client.force_login(self.expert_user)

        response = self.client.get(reverse('expert-details', kwargs={'pk': listing.pk}))

        self.assertEqual(response.status_code, 403)


    def test_listing_verify_list_view_staff_success(self):
        staff_user = baker.make(ProfileBaseUser,is_staff=True)

        unverified = self.make_listing()

        other_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.EX)
        verified = self.make_listing(user=other_user,is_verified=True)

        self.client.force_login(staff_user)

        response = self.client.get(reverse('expert-verify-list'))

        results = list(response.context['listing_list'])

        self.assertEqual(response.status_code, 200)
        self.assertIn(unverified, results)
        self.assertNotIn(verified, results)

    def test_listing_verify_list_view_non_staff_forbidden(self):
        self.client.force_login(self.expert_user)

        response = self.client.get(reverse('expert-verify-list'))

        self.assertEqual(response.status_code, 403)


    def test_listing_verify_detail_view_pdf_context(self):
        listing = self.make_listing()
        staff_user = baker.make(ProfileBaseUser,is_staff=True)

        self.client.force_login(staff_user)

        response = self.client.get(reverse('expert-verify-details', kwargs={'pk': listing.pk}))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['proof_is_pdf'])
        self.assertFalse(response.context['proof_is_image'])

    def test_listing_verify_detail_view_post_success(self):
        listing = self.make_listing()
        staff_user = baker.make(ProfileBaseUser,is_staff=True)

        self.client.force_login(staff_user)

        with patch('experts.views.enqueue_verify_email') as mock_email:
            with self.captureOnCommitCallbacks(execute=True):
                response = self.client.post(reverse('expert-verify-details', kwargs={'pk': listing.pk}))

            listing.refresh_from_db()

            self.assertEqual(response.status_code, 302)
            self.assertTrue(listing.is_verified)
            mock_email.assert_called_once_with(listing_id=listing.pk)

    def test_listing_verify_detail_view_no_duplicate_email(self):
        listing = self.make_listing(is_verified=True)
        staff_user = baker.make(ProfileBaseUser,is_staff=True)

        self.client.force_login(staff_user)

        with patch('experts.views.enqueue_verify_email') as mock_email:
            with self.captureOnCommitCallbacks(execute=True):
                response = self.client.post(reverse('expert-verify-details', kwargs={'pk': listing.pk}))

            self.assertEqual(response.status_code, 302)
            mock_email.assert_not_called()

    def test_listing_verify_detail_view_non_staff_forbidden(self):
        listing = self.make_listing()
        self.client.force_login(self.expert_user)

        response = self.client.get(reverse('expert-verify-details', kwargs={'pk': listing.pk}))

        self.assertEqual(response.status_code, 403)