import logging
from celery import shared_task
from appointments_api.models import Appointment
from communications.services import create_conversation_for_appointment
logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def make_conversation_after_confirmation(self, appointment_id):
    try:
        appointment = Appointment.objects.select_related('client','expert_listing__profile').get(pk=appointment_id)

    except Appointment.DoesNotExist:
        logger.warning('Appointment %s does not exist.', appointment_id)
        return {'status': 'missing', 'appointment_id': appointment_id}

    try:
        conversation, created = create_conversation_for_appointment(appointment)

        if not created and conversation is None:
            logger.warning('Appointment %s is not eligible for conversation.', appointment_id)
            return {'status': 'invalid_appointment', 'appointment_id': appointment_id}

        if created:
            logger.info('Conversation %s successfully created.', conversation.pk)
            return {'status': 'created', 'conversation_id': conversation.pk}

        logger.info('Conversation %s already exists.', conversation.pk)
        return {'status': 'existing', 'conversation_id': conversation.pk}

    except Exception as exc:
        logger.exception('Failed to create conversation for appointment %s.', appointment_id)
        raise self.retry(exc=exc)