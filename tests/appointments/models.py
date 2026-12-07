from datetime import timedelta

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.utils import timezone
from model_bakery import baker

from accounts.models import ProfileBaseUser
from appointments_api.models import Appointment
from experts.models import ExpertsListing


class AppointmentModelTests(TestCase):

    def setUp(self):
        self.client_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.CL)
        self.expert_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.EX)

        self.listing = baker.make(
            ExpertsListing,
            profile=self.expert_user.profile,
            experience_years=5,
            consultation_price='50.00',
            proof_of_education='proof.pdf')

    def make_appointment(self, filename='document.pdf', content=None):
        document = SimpleUploadedFile(filename,content or b'%PDF-1.4\n1 0 obj\n<<>>\nendobj\n%%EOF',content_type='application/pdf')

        return baker.make(
            Appointment,
            client=self.client_user.profile,
            expert_listing=self.listing,
            start_at=timezone.now(),
            end_at=timezone.now() + timedelta(hours=1),
            subject='Consultation',
            description='Test appointment description',
            document=document)

    def test_appointment_default_status__success(self):
        appointment = self.make_appointment()

        self.assertEqual(appointment.status, Appointment.StatusChoice.PE)
        self.assertIsNotNone(appointment.created_at)
        self.assertIsNotNone(appointment.updated_at)

    def test_appointment_foreign_keys__success(self):
        appointment = self.make_appointment()

        self.assertEqual(appointment.client, self.client_user.profile)
        self.assertEqual(appointment.expert_listing, self.listing)

    def test_appointment_valid_document__success(self):
        appointment = self.make_appointment()

        appointment.full_clean()

    def test_appointment_invalid_extension__failed(self):
        appointment = self.make_appointment(filename='document.txt')

        with self.assertRaises(ValidationError):
            appointment.full_clean()

    def test_appointment_invalid_file_content__failed(self):
        appointment = self.make_appointment(content=b'This is not a valid PDF file.')

        with self.assertRaises(ValidationError):
            appointment.full_clean()

    def test_appointment_expert_listing_set_null_on_delete(self):
        appointment = self.make_appointment()

        self.listing.delete()
        appointment.refresh_from_db()

        self.assertIsNone(appointment.expert_listing)