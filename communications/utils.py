import logging
from communications.tasks import make_conversation_after_confirmation

logger = logging.getLogger(__name__)


def enqueue_conversation_after_confirmation(appointment_id):
    try:
        return make_conversation_after_confirmation.apply_async(args=[appointment_id],queue='others')
    except Exception:
        logger.exception('Unable to make conversation with the given info %s', appointment_id)
        return None