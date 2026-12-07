from unittest.mock import patch

from django.core.files.base import ContentFile
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from model_bakery import baker

from accounts.models import ProfileBaseUser
from experts.forms import ExpertsListingDeleteForm, ExpertsListingsEditForm, ExpertsListingsCreateForm
from experts.models import ExpertsListing, Specializations


class ExpertsFormsTests(TestCase):
    def setUp(self):
        self.expert_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.EX)
        self.specialization = baker.make(Specializations)

        self.listing = baker.make(
            ExpertsListing,
            profile=self.expert_user.profile,
            experience_years=5,
            consultation_price=2,
            proof_of_education='existing-proof.pdf')

        self.listing.specialization.add(self.specialization)

        self.valid_data = {
            'title': 'Python Developer',
            'description': 'Professional Python development services.',
            'specialization': [self.specialization.pk],
            'experience_years': 40,
            'consultation_price': '50.00',
            'city': 'Sofia',
        }

        self.valid_file = SimpleUploadedFile(
            'proof.pdf',
            b'%PDF-1.4\n1 0 obj\n<<>>\nendobj\n%%EOF',content_type='application/pdf')

    def test_listing_create_form_valid_data__success(self):
        form = ExpertsListingsCreateForm(data=self.valid_data,files={'proof_of_education': self.valid_file})

        self.assertTrue(form.is_valid(), form.errors)

    def test_listing_create_form_title_whitespace__failed(self):
        data = self.valid_data.copy()
        data['title'] = '     '

        form = ExpertsListingsCreateForm(data=data,files={'proof_of_education': self.valid_file})

        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)

    def test_listing_create_form_title_under_min_length__failed(self):
        data = self.valid_data.copy()
        data['title'] = 'Dev'

        form = ExpertsListingsCreateForm(data=data,files={'proof_of_education': self.valid_file})

        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)

    def test_listing_create_form_description_under_min_length__failed(self):
        data = self.valid_data.copy()
        data['description'] = 'Too short'

        form = ExpertsListingsCreateForm(data=data,files={'proof_of_education': self.valid_file})

        self.assertFalse(form.is_valid())
        self.assertIn('description', form.errors)

    def test_listing_create_form_price_under_minimum__failed(self):
        data = self.valid_data.copy()
        data['consultation_price'] = '0.99'

        form = ExpertsListingsCreateForm(data=data,files={'proof_of_education': self.valid_file})

        self.assertFalse(form.is_valid())
        self.assertIn('consultation_price', form.errors)

    def test_listing_create_form_experience_invalid_value__failed(self):
        data = self.valid_data.copy()
        data['experience_years'] = 51

        form = ExpertsListingsCreateForm(data=data,files={'proof_of_education': self.valid_file})

        self.assertFalse(form.is_valid())
        self.assertIn('experience_years', form.errors)

    def test_listing_create_form_city_whitespace__failed(self):
        data = self.valid_data.copy()
        data['city'] = '     '

        form = ExpertsListingsCreateForm(data=data,files={'proof_of_education': self.valid_file})

        self.assertFalse(form.is_valid())
        self.assertIn('city', form.errors)

    def test_listing_create_form_city_invalid_length__failed(self):
        data = self.valid_data.copy()
        data['city'] = 'S' * 21

        form = ExpertsListingsCreateForm(data=data,files={'proof_of_education': self.valid_file})

        self.assertFalse(form.is_valid())
        self.assertIn('city', form.errors)

    def test_listing_create_form_invalid_file_extension__failed(self):
        invalid_file = SimpleUploadedFile(
            'proof.txt',
            b'Invalid file content',
            content_type='text/plain'
        )

        form = ExpertsListingsCreateForm(data=self.valid_data,files={'proof_of_education': invalid_file})

        self.assertFalse(form.is_valid())
        self.assertIn('proof_of_education', form.errors)

    def test_listing_edit_form_valid_data__success(self):
        data = {
            'description': 'Updated professional Python development services.',
            'specialization': [self.specialization.pk],
            'experience_years': 8,
            'consultation_price': '75.00',
            'city': 'Plovdiv',
        }

        form = ExpertsListingsEditForm(data=data,instance=self.listing)

        self.assertTrue(form.is_valid(), form.errors)

    def test_listing_edit_form_excluded_fields(self):
        form = ExpertsListingsEditForm(instance=self.listing)

        self.assertNotIn('title', form.fields)
        self.assertNotIn('proof_of_education', form.fields)

    def test_listing_delete_form_fields_disabled(self):
        form = ExpertsListingDeleteForm(instance=self.listing)

        for field in form.fields.values():
            self.assertTrue(field.disabled)

    def test_listing_delete_form_prevents_data_tampering(self):
        data = {
            'title': 'Tampered title',
            'description': 'Tampered description with enough characters.',
            'specialization': [],
            'experience_years': 40,
            'consultation_price': '999.99',
            'city': 'Varna',
            'proof_of_education': 'fake.pdf',
        }

        with (
            patch.object(self.listing.proof_of_education.storage, 'size', return_value=64),
            patch.object(
                self.listing.proof_of_education.storage,
                'open',
                return_value=ContentFile(b'%PDF-1.4\n1 0 obj\n<<>>\nendobj\n%%EOF'),
            ),
        ):
            form = ExpertsListingDeleteForm(data=data,instance=self.listing)

            self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data['title'], self.listing.title)
        self.assertEqual(form.cleaned_data['description'], self.listing.description)
        self.assertEqual(form.cleaned_data['experience_years'],self.listing.experience_years)
        self.assertEqual(form.cleaned_data['consultation_price'],self.listing.consultation_price)
        self.assertEqual(form.cleaned_data['city'], self.listing.city)
