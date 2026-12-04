import logging
from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone
from appointments_api.models import Appointment
logger = logging.getLogger(__name__)



@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def send_appointment_pending_email(self, appointment_id):
    try:
        appointment = Appointment.objects.select_related('client__user','expert_listing__profile__user').get(pk=appointment_id)
    except Appointment.DoesNotExist:
        logger.warning('Appointment %s does not exist.', appointment_id)
        return {'status': 'missing', 'appointment_id': appointment_id}

    try:
        if not appointment.expert_listing:
            logger.warning('Appointment %s has no expert listing.', appointment_id)
            return {'status': 'missing_listing', 'appointment_id': appointment_id}

        expert = appointment.expert_listing.profile.user
        client = appointment.client.user

        if not expert.email:
            logger.warning('Expert %s has no email address.', expert.pk)
            return {'status': 'missing_email', 'appointment_id': appointment_id}

        appointment_date = timezone.localtime(appointment.start_at)

        send_mail(
            subject='New Appointment Request – HyperVerdict',
            message=(
                f"Hello, {expert.first_name} {expert.last_name}!\n\n"
                f"You have received a new appointment request.\n\n"
                f"CLIENT INFORMATION\n\n"
                f"Name: {client.first_name} {client.last_name}\n"
                f"Email: {client.email}\n\n"
                f"APPOINTMENT DETAILS\n\n"
                f"Subject: {appointment.subject}\n"
                f"Description: {appointment.description}\n"
                f"Date: {appointment_date.strftime('%d.%m.%Y')}\n"
                f"Time: {appointment_date.strftime('%H:%M')}\n"
                f"Status: Pending\n\n"
                f"Please log in to HyperVerdict to review and approve or reject "
                f"this appointment request.\n\n"
                f"Best regards,\n"
                f"The HyperVerdict Team"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[expert.email],
            fail_silently=False,
        )

        logger.info('Appointment notification successfully sent to %s', expert.email)
        return {'status': 'sent', 'appointment_id': appointment_id}

    except Exception as exc:
        logger.exception('Failed to send appointment notification.')
        raise self.retry(exc=exc)


@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def send_appointment_decision_email(self, appointment_id):
    try:
        appointment = Appointment.objects.select_related('client__user','expert_listing__profile__user').get(pk=appointment_id)
    except Appointment.DoesNotExist:
        logger.warning('Appointment %s does not exist.', appointment_id)
        return {'status': 'missing', 'appointment_id': appointment_id}

    try:
        client = appointment.client.user

        if not client.email:
            logger.warning('Client %s has no email address.', client.pk)
            return {'status': 'missing_email', 'appointment_id': appointment_id}

        if appointment.status == Appointment.StatusChoice.C:
            subject = 'Appointment Confirmed – HyperVerdict'
            decision_message = 'Your appointment has been successfully confirmed.'

        elif appointment.status == Appointment.StatusChoice.RE:
            subject = 'Appointment Rejected – HyperVerdict'
            decision_message = 'Unfortunately, your appointment request has been rejected.'

        else:
            return {'status': 'invalid_status', 'appointment_id': appointment_id}

        appointment_date = timezone.localtime(appointment.start_at)
        expert_name = 'your professional'

        if appointment.expert_listing:
            expert = appointment.expert_listing.profile.user
            expert_name = f'{expert.first_name} {expert.last_name}'

        send_mail(
            subject=subject,
            message=(
                f"Hello, {client.first_name} {client.last_name}!\n\n"
                f"{decision_message}\n\n"
                f"APPOINTMENT DETAILS\n\n"
                f"Professional: {expert_name}\n"
                f"Subject: {appointment.subject}\n"
                f"Date: {appointment_date.strftime('%d.%m.%Y')}\n"
                f"Time: {appointment_date.strftime('%H:%M')}\n"
                f"Status: {appointment.get_status_display()}\n\n"
                f"Thank you for using HyperVerdict.\n\n"
                f"Best regards,\n"
                f"The HyperVerdict Team"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[client.email],
            fail_silently=False,)

        logger.info('Appointment decision email successfully sent to %s', client.email)
        return {'status': 'sent', 'appointment_id': appointment_id}

    except Exception as exc:
        logger.exception('Failed to send appointment decision email.')
        raise self.retry(exc=exc)