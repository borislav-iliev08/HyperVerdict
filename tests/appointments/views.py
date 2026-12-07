from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth.models import Permission
from django.http import HttpResponseRedirect
from django.test import TestCase
from django.utils import timezone
from model_bakery import baker

from rest_framework.test import APIRequestFactory, force_authenticate

from accounts.models import ProfileBaseUser
from appointments_api.models import Appointment
from appointments_api.views import AppointmentCreateAPIView,AppointmentListAPIView,AppointmentAvailabilityAPIView,AppointmentDecisionAPIView,AppointmentDetailAPIView
from experts.models import ExpertsListing


class AppointmentViewsTests(TestCase):

    def setUp(self):
        self.factory = APIRequestFactory()

        self.client_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.CL)
        self.expert_user = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.EX)
        self.client_user.groups.clear()
        self.expert_user.groups.clear()

        self.listing = baker.make(
            ExpertsListing,
            profile=self.expert_user.profile,
            experience_years=5,
            consultation_price='50.00',
            proof_of_education='proof.pdf'
        )

    def grant_permission(self, user, codename):
        permission = Permission.objects.get(content_type__app_label='appointments',codename=codename)
        user.user_permissions.add(permission)

    def make_appointment(self, client=None, **kwargs):
        return baker.make(
            Appointment,
            client=client or self.client_user.profile,
            expert_listing=self.listing,
            start_at=timezone.now() + timedelta(days=2),
            end_at=timezone.now() + timedelta(days=2, hours=1),
            document='document.pdf',
            **kwargs)

    def test_appointment_create_without_permission(self):
        request = self.factory.get('/')
        force_authenticate(request, user=self.client_user)

        response = AppointmentCreateAPIView.as_view()(request,listing_pk=self.listing.pk)

        self.assertEqual(response.status_code, 403)

    def test_appointment_list_only_own_appointments(self):
        appointment = self.make_appointment()

        outsider = baker.make(ProfileBaseUser,role=ProfileBaseUser.RoleChoice.CL)
        other_appointment = self.make_appointment(client=outsider.profile)

        self.grant_permission(self.client_user, 'view_appointment')

        request = self.factory.get('/')
        force_authenticate(request, user=self.client_user)

        response = AppointmentListAPIView.as_view()(request)

        results = list(response.data['appointments_api'])

        self.assertIn(appointment, results)
        self.assertNotIn(other_appointment, results)

    @patch('appointments_api.views.get_available_appointment_slots')
    def test_appointment_availability_success(self, mock_slots):
        mock_slots.return_value = [('09:00', '09:00')]

        self.grant_permission(self.client_user, 'add_appointment')

        selected_date = (timezone.localdate() + timedelta(days=2)).isoformat()

        request = self.factory.get('/', {'listing_pk': self.listing.pk,'date': selected_date})
        force_authenticate(request, user=self.client_user)

        response = AppointmentAvailabilityAPIView.as_view()(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['available_slots']), 1)
        mock_slots.assert_called_once()

    def test_appointment_detail_expert_can_decide(self):
        appointment = self.make_appointment()

        self.grant_permission(self.expert_user, 'view_appointment')

        request = self.factory.get('/')
        force_authenticate(request, user=self.expert_user)

        response = AppointmentDetailAPIView.as_view()(request,pk=appointment.pk)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['is_expert'])
        self.assertTrue(response.data['can_decide'])

    def test_appointment_confirmation_success(self):
        appointment = self.make_appointment()

        self.grant_permission(self.expert_user, 'change_appointment')

        request = self.factory.post('/',{'status': Appointment.StatusChoice.C},format='json')
        force_authenticate(request, user=self.expert_user)

        with (
            patch('appointments_api.views.enqueue_appointment_decision_email') as email_mock,
            patch('appointments_api.views.enqueue_conversation_after_confirmation') as conversation_mock,
            patch('appointments_api.views.messages.success'),
            patch('appointments_api.views.redirect',return_value=HttpResponseRedirect('/')),
        ):
            with self.captureOnCommitCallbacks(execute=True):
                response = AppointmentDecisionAPIView.as_view()(request,pk=appointment.pk)

        appointment.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(appointment.status, Appointment.StatusChoice.C)
        email_mock.assert_called_once_with(appointment.pk)
        conversation_mock.assert_called_once_with(appointment.pk)