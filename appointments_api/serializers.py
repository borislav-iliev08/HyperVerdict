from datetime import date, datetime, time

from django.utils import timezone
from rest_framework import serializers

from appointments_api.models import Appointment
from appointments_api.services import APPOINTMENT_SLOTS, get_available_appointment_slots


class AppointmentAvailabilitySerializer(serializers.Serializer):
    listing_pk = serializers.IntegerField(min_value=1)
    date = serializers.DateField()


class AppointmentCreateSerializer(serializers.ModelSerializer):
    appointment_date = serializers.DateField()
    slot = serializers.ChoiceField(choices=APPOINTMENT_SLOTS)

    class Meta:
        model = Appointment
        fields = ['appointment_date', 'slot', 'subject', 'description', 'document']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        expert_listing = self.context.get('expert_listing')

        selected_date = (self.initial_data.get('appointment_date')if hasattr(self, 'initial_data')
                         else None) or self.context.get('availability_date')

        if isinstance(selected_date, str):
            try:
                selected_date = date.fromisoformat(selected_date)
            except ValueError:
                selected_date = None

        self.available_slots = []

        if expert_listing and selected_date:
            self.available_slots = get_available_appointment_slots(expert_listing,selected_date)

            self.fields['slot'].choices = self.available_slots
            self.fields['appointment_date'].initial = selected_date
        else:
            self.fields['slot'].choices = []

    def validate_appointment_date(self, appointment_date):
        if appointment_date < timezone.localdate():
            raise serializers.ValidationError('Please select a future date.')

        return appointment_date

    def validate(self, attrs):
        appointment_date = attrs.get('appointment_date')
        slot = attrs.get('slot')

        if appointment_date and slot:
            start_time = time.fromisoformat(slot)
            end_time = time(start_time.hour + 1, start_time.minute)

            start_at = timezone.make_aware(datetime.combine(appointment_date, start_time))

            end_at = timezone.make_aware(datetime.combine(appointment_date, end_time))

            if start_at <= timezone.now():
                raise serializers.ValidationError({'slot': 'Please select a future time slot.'})

            if slot not in dict(self.available_slots):
                raise serializers.ValidationError({'slot': 'This time slot is already booked. Please select another time.'})

        return attrs

    def create(self, validated_data):
        appointment_date = validated_data.pop('appointment_date')
        slot = validated_data.pop('slot')

        start_time = time.fromisoformat(slot)
        end_time = time(start_time.hour + 1, start_time.minute)

        validated_data['start_at'] = timezone.make_aware(datetime.combine(appointment_date, start_time))

        validated_data['end_at'] = timezone.make_aware(datetime.combine(appointment_date, end_time))

        return super().create(validated_data)

class AppointmentDecisionSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=[
        (Appointment.StatusChoice.C, 'Confirmed'),
        (Appointment.StatusChoice.RE, 'Rejected'),])