from datetime import datetime, time, timedelta
from django.utils import timezone
from appointments_api.models import Appointment


APPOINTMENT_SLOTS = [
    ('07:00', '07:00 - 08:00'),
    ('09:00', '09:00 - 10:00'),
    ('11:00', '11:00 - 12:00'),
]


def get_available_appointment_slots(expert_listing, selected_date):
    day_start = timezone.make_aware(datetime.combine(selected_date, time.min))
    day_end = day_start + timedelta(days=1)

    booked_appointments = Appointment.objects.filter(
        expert_listing=expert_listing,
        start_at__lt=day_end,
        end_at__gt=day_start,
        status__in=[Appointment.StatusChoice.PE,Appointment.StatusChoice.C]).values_list('start_at', 'end_at')

    available_slots = []

    for slot, label in APPOINTMENT_SLOTS:
        start_at = timezone.make_aware(datetime.combine(selected_date, time.fromisoformat(slot)))
        end_at = start_at + timedelta(hours=1)

        if start_at <= timezone.now():
            continue

        occupied = any(booked_start < end_at and booked_end > start_at for booked_start, booked_end in booked_appointments)

        if not occupied:
            available_slots.append((slot, label))

    return available_slots