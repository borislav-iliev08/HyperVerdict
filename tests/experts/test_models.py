from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.test import TestCase
from model_bakery import baker

from accounts.models import ProfileBaseUser
from experts.models import ExpertsListing, Specializations
from experts.valdators import file_size_validator, validate_file_content


class ExpertsModelsTests(TestCase):
    def setUp(self):
        self.expert_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.EX)

        self.specialization = baker.make(
            Specializations,
            name='Python',
            category=Specializations.CategoryChoices.PR,
            description='Python development specialization')

        self.listing = baker.make(
            ExpertsListing,
            profile=self.expert_user.profile,
            title='Python Developer',
            description='Professional Python development services.',
            experience_years=5,
            consultation_price=Decimal('50.00'),
            city='Sofia',
            proof_of_education='accounts/test.pdf'
        )

        self.listing.specialization.add(self.specialization)


    def test_listing_default_is_verified__false(self):
        self.assertFalse(self.listing.is_verified)

    def test_listing_experience_years_min__success(self):
        self.listing.experience_years = 1

        self.assertIsNone(self.listing.full_clean(exclude=['proof_of_education']))

    def test_listing_experience_years_max__success(self):
        self.listing.experience_years = 50

        self.assertIsNone( self.listing.full_clean(exclude=['proof_of_education']))

    def test_listing_experience_years_under_min__failed(self):
        self.listing.experience_years = 0

        with self.assertRaises(ValidationError):
            self.listing.full_clean(exclude=['proof_of_education'])

    def test_listing_experience_years_over_max__failed(self):
        self.listing.experience_years = 51

        with self.assertRaises(ValidationError):
            self.listing.full_clean(exclude=['proof_of_education'])

    def test_listing_consultation_price_under_min__failed(self):
        self.listing.consultation_price = Decimal('0.99')

        with self.assertRaises(ValidationError):
            self.listing.full_clean(exclude=['proof_of_education'])

    def test_listing_profile_one_to_one_unique__failed(self):
        second_listing = baker.prepare(
            ExpertsListing,
            profile=self.expert_user.profile,
            title='Another Listing',
            description='Another professional description.',
            experience_years=5,
            consultation_price=Decimal('40.00'),
            city='Plovdiv',
            proof_of_education='accounts/second.pdf'
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                second_listing.save()


    def test_specialization_unique_name__failed(self):
        second_specialization = baker.prepare(
            Specializations,
            name=self.specialization.name,
            category=Specializations.CategoryChoices.PR,
            description='Another description')

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                second_specialization.save()

    def test_specialization_valid_category__success(self):
        self.assertCountEqual(Specializations.CategoryChoices.values,['Real Estate', 'Legal', 'Programming'] )

    def test_specialization_string_representation(self):
        self.assertEqual(str(self.specialization), 'Python')

    def test_file_size_validator__valid_size(self):
        uploaded_file = SimpleUploadedFile('document.pdf',b'%PDF-1.4')

        self.assertIs(file_size_validator(uploaded_file), uploaded_file)

    def test_file_size_validator__failed_over_limit(self):
        uploaded_file = SimpleUploadedFile('large.pdf', b'a' * (20 * 1024 * 1024 + 1))

        with self.assertRaisesMessage(ValidationError,'File size cannot exceed 20 MB.'):
            file_size_validator(uploaded_file)


    def test_validate_file_content__valid_pdf(self):
        uploaded_file = SimpleUploadedFile('document.pdf',b'%PDF-1.4\n1 0 obj\n<<>>\nendobj\n%%EOF')

        self.assertIs(validate_file_content(uploaded_file), uploaded_file)
        self.assertEqual(uploaded_file.tell(), 0)

    def test_validate_file_content__invalid_content(self):
        uploaded_file = SimpleUploadedFile('document.pdf',b'This is not a valid PDF or image file.')

        with self.assertRaisesMessage(ValidationError,'Invalid file content. Only PDF, JPG, JPEG and PNG files are allowed.'):
            validate_file_content(uploaded_file)


    def test_file_extension_validator__valid_extension(self):
        uploaded_file = SimpleUploadedFile('document.pdf',b'test content')

        validator = ExpertsListing._meta.get_field('proof_of_education').validators[0]

        self.assertIsNone(validator(uploaded_file))

    def test_file_extension_validator__invalid_extension(self):
        uploaded_file = SimpleUploadedFile('document.txt',b'test content')

        validator = ExpertsListing._meta.get_field('proof_of_education').validators[0]

        with self.assertRaises(ValidationError):
            validator(uploaded_file)