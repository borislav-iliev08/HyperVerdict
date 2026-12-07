from datetime import timedelta
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.utils import timezone
from model_bakery import baker
from accounts.models import ProfileBaseUser
from appointments_api.models import Appointment
from appointments_api.serializers import AppointmentAvailabilitySerializer,AppointmentCreateSerializer,AppointmentDecisionSerializer
from experts.models import ExpertsListing


class AppointmentSerializersTests(TestCase):
    def setUp(self):
        self.client_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.CL)
        self.expert_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.EX)

        self.listing = baker.make(
            ExpertsListing,
            profile=self.expert_user.profile,
            experience_years=5,
            consultation_price='50.00',
            proof_of_education='proof.pdf')

        self.future_date = (timezone.localdate() + timedelta(days=2))

    def make_data(self):
        return {
            'appointment_date': self.future_date.isoformat(),
            'slot': '10:00',
            'subject': 'Consultation',
            'description': 'Test appointment description',
            'document': SimpleUploadedFile(
                'document.pdf',
                b'%PDF-1.4\n1 0 obj\n<<>>\nendobj\n%%EOF',
                content_type='application/pdf')}

    def test_availability_serializer_valid_data(self):
        serializer = AppointmentAvailabilitySerializer(data={'listing_pk': self.listing.pk,'date': self.future_date.isoformat()})

        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_availability_serializer_invalid_listing_pk(self):
        serializer = AppointmentAvailabilitySerializer(data={'listing_pk': 0,'date': self.future_date.isoformat()})

        self.assertFalse(serializer.is_valid())
        self.assertIn('listing_pk', serializer.errors)

    @patch('appointments_api.serializers.get_available_appointment_slots')
    def test_create_serializer_valid_data__success(self, mock_slots):
        mock_slots.return_value = [('10:00', '10:00')]

        serializer = AppointmentCreateSerializer(data=self.make_data(),context={'expert_listing': self.listing})

        self.assertTrue(serializer.is_valid(), serializer.errors)

        appointment = serializer.save(client=self.client_user.profile,expert_listing=self.listing)

        self.addCleanup(appointment.document.delete, save=False)

        self.assertEqual(appointment.client, self.client_user.profile)
        self.assertEqual(appointment.status, Appointment.StatusChoice.PE)
        self.assertEqual(appointment.start_at.date(), self.future_date)
        self.assertEqual(appointment.end_at - appointment.start_at,timedelta(hours=1))

    @patch('appointments_api.serializers.get_available_appointment_slots')
    def test_create_serializer_past_date__failed(self, mock_slots):
        mock_slots.return_value = [('10:00', '10:00')]

        data = self.make_data()
        data['appointment_date'] = (timezone.localdate() - timedelta(days=1)).isoformat()

        serializer = AppointmentCreateSerializer(data=data,context={'expert_listing': self.listing})

        self.assertFalse(serializer.is_valid())
        self.assertIn('appointment_date', serializer.errors)

    @patch('appointments_api.serializers.get_available_appointment_slots')
    def test_create_serializer_unavailable_slot__failed(self, mock_slots):
        mock_slots.return_value = [('11:00', '11:00')]

        serializer = AppointmentCreateSerializer(data=self.make_data(),context={'expert_listing': self.listing})

        self.assertFalse(serializer.is_valid())
        self.assertIn('slot', serializer.errors)

    def test_decision_serializer_invalid_status__failed(self):
        serializer = AppointmentDecisionSerializer(data={
            'status': Appointment.StatusChoice.PE})

        self.assertFalse(serializer.is_valid())
        self.assertIn('status', serializer.errors)