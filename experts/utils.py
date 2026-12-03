from experts.tasks import send_listing_created_email, send_listing_verified_email
import logging
logger = logging.getLogger(__name__)


def enqueue_listing_email(listing_id):
    try:
        return send_listing_created_email.apply_async(args=[listing_id],queue='others')
    except Exception:
        logger.exception('Unable to enqueue listing email for listing %s',listing_id)

        return None


def enqueue_verify_email(listing_id):
    try:
        return send_listing_verified_email.apply_async(args=[listing_id],queue='others')
    except Exception:
        logger.exception('Unable to enqueue listing verify email for verify %s', listing_id)

        return None