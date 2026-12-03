
import logging

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from experts.models import ExpertsListing

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def send_listing_created_email(self, listing_id):
    try:
        listing = ExpertsListing.objects.select_related('profile__user').get(pk=listing_id)
    except ExpertsListing.DoesNotExist:
        logger.warning('Listing %s does not exist.', listing_id)
        return {'status': 'missing', 'listing_id': listing_id}

    try:
        send_mail(
            subject="Expert Listing Submitted – Waiting Admin Verification",
            message=(
                f"Hello, {listing.profile.user.first_name} {listing.profile.user.last_name}!\n\n"
                f"YOUR EXPERT LISTING HAS BEEN SUCCESSFULLY SUBMITTED!\n\n"
                f"We are pleased to inform you that your expert listing has been "
                f"successfully submitted to HyperVerdict.\n\n"
                f"LISTING DETAILS\n\n"
                f"Title: {listing.title}\n"
                f"City: {listing.city}\n"
                f"Consultation Price: {listing.consultation_price}\n"
                f"Experience: {listing.experience_years} years\n\n"
                f"ADMIN VERIFICATION PENDING\n\n"
                f"Your listing is currently awaiting review and verification "
                f"by our administration team.\n\n"
                f"Once an administrator reviews and approves your listing, "
                f"it will be marked as verified on HyperVerdict.\n\n"
                f"WHAT'S NEXT?\n\n"
                f"1. Wait for our administration team to review your submission.\n"
                f"2. Keep your profile and listing information up to date.\n"
                f"3. You will be able to see the verification status of your listing on your account.\n\n"
                f"Thank you for choosing HyperVerdict and becoming part of our "
                f"professional community.\n\n"
                f"Best regards,\n"
                f"The HyperVerdict Team"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[listing.profile.user.email],
            fail_silently=False,
        )

        logger.info(
            'Listing submission confirmation email sent to %s',listing.profile.user.email)
        return {'status': 'sent', 'user_id': listing.profile.user_id}

    except Exception as exc:
        logger.exception(
            'Failed to send listing submission confirmation email to %s',listing.profile.user.email)
        raise self.retry(exc=exc)



@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def send_listing_verified_email(self, listing_id):
    try:
        listing = ExpertsListing.objects.select_related('profile__user').get(pk=listing_id)
    except ExpertsListing.DoesNotExist:
        logger.warning('Listing %s does not exist.', listing_id)
        return {'status': 'missing', 'listing_id': listing_id}

    try:
        send_mail(
            subject="Your Expert Listing Has Been Verified – HyperVerdict",
            message=(
                f"Hello, {listing.profile.user.first_name} {listing.profile.user.last_name}!\n\n"
                f"YOUR EXPERT LISTING HAS BEEN SUCCESSFULLY VERIFIED!\n\n"
                f"We are pleased to inform you that our administration team has reviewed "
                f"and approved your expert listing on HyperVerdict.\n\n"
                f"LISTING DETAILS\n\n"
                f"Title: {listing.title}\n"
                f"City: {listing.city}\n"
                f"Consultation Price: {listing.consultation_price}\n"
                f"Experience: {listing.experience_years} years\n\n"
                f"YOUR LISTING IS NOW VERIFIED!\n\n"
                f"Your professional listing has successfully passed our verification "
                f"process and is now marked as verified on HyperVerdict.\n\n"
                f"WHAT'S NEXT?\n\n"
                f"1. Keep your listing information accurate and up to date.\n"
                f"2. Monitor your account for appointment requests.\n"
                f"3. Respond to clients and provide professional assistance.\n\n"
                f"Thank you for choosing HyperVerdict and being part of our "
                f"professional community.\n\n"
                f"Best regards,\n"
                f"The HyperVerdict Team"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[listing.profile.user.email],
            fail_silently=False,
        )

        logger.info(
            'Listing verification confirmation email sent to %s',
            listing.profile.user.email
        )
        return {'status': 'sent', 'user_id': listing.profile.user_id}

    except Exception as exc:
        logger.exception(
            'Failed to send listing verification confirmation email to %s',
            listing.profile.user.email
        )
        raise self.retry(exc=exc)