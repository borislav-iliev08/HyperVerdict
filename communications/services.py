from communications.models import Conversation
from appointments_api.models import Appointment


def create_conversation_for_appointment(appointment):
    if appointment.status != Appointment.StatusChoice.C or not appointment.expert_listing:
        return None, False
    conversation, created = Conversation.objects.get_or_create(
        client=appointment.client,expert=appointment.expert_listing.profile)

    return conversation, created