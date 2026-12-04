import logging
from appointments_api.tasks import send_appointment_pending_email, send_appointment_decision_email
logger = logging.getLogger(__name__)


def enqueue_appointment_pending_email(appointment_id):
    try:
        return send_appointment_pending_email.apply_async(args=[appointment_id],queue='api')
    except Exception:
        logger.exception('Unable to enqueue appointment pending email for appointment %s', appointment_id)
        return None


def enqueue_appointment_decision_email(appointment_id):
    try:
        return send_appointment_decision_email.apply_async(args=[appointment_id],queue='api')
    except Exception:
        logger.exception('Unable to enqueue appointment decision email for appointment %s', appointment_id)
        return None