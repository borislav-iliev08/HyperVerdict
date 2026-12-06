import calendar
from collections import defaultdict
from datetime import datetime, time
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser, JSONParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.renderers import TemplateHTMLRenderer
from rest_framework.response import Response
from rest_framework.views import APIView
from appointments_api.models import Appointment
from appointments_api.permissions import HasRequiredDjangoPermission
from appointments_api.serializers import AppointmentCreateSerializer, AppointmentAvailabilitySerializer, AppointmentDecisionSerializer
from appointments_api.services import get_available_appointment_slots
from appointments_api.utils import enqueue_appointment_pending_email, enqueue_appointment_decision_email
from communications.utils import enqueue_conversation_after_confirmation
from experts.models import ExpertsListing



class AppointmentCreateAPIView(APIView):
    permission_classes = [IsAuthenticated,HasRequiredDjangoPermission]
    required_permission = 'appointments.add_appointment'
    renderer_classes = [TemplateHTMLRenderer]
    parser_classes = [FormParser, MultiPartParser, JSONParser]
    template_name = 'appointments/create.html'

    def get(self, request, listing_pk):
        listing = get_object_or_404(ExpertsListing, pk=listing_pk)

        selected_date = request.GET.get('availability_date')

        serializer = AppointmentCreateSerializer(
            context={'expert_listing': listing,'availability_date': selected_date})

        return Response({
            'serializer': serializer,
            'listing': listing,
            'selected_date': selected_date,
            'available_slots': serializer.fields['slot'].choices})

    def post(self, request, listing_pk):
        listing = get_object_or_404(ExpertsListing, pk=listing_pk)

        serializer = AppointmentCreateSerializer(data=request.data,context={'expert_listing': listing})

        if serializer.is_valid():
            appointment = serializer.save(client=request.user.profile, expert_listing=listing)

            transaction.on_commit(lambda: enqueue_appointment_pending_email(appointment.pk))

            return redirect('expert-details', pk=listing.pk)

        return Response({
            'serializer': serializer,
            'listing': listing,
            'selected_date': request.data.get('appointment_date'),
            'available_slots': serializer.fields['slot'].choices}, status=status.HTTP_400_BAD_REQUEST)


class AppointmentListAPIView(APIView):
    permission_classes = [IsAuthenticated, HasRequiredDjangoPermission]
    required_permission = 'appointments.view_appointment'
    renderer_classes = [TemplateHTMLRenderer]
    template_name = 'appointments/calendar-list.html'

    def get(self, request):
        today = timezone.localdate()
        month_start = today.replace(day=1)

        if today.month == 12:
            next_month = month_start.replace(year=today.year + 1, month=1)
        else:
            next_month = month_start.replace(month=today.month + 1)

        start_datetime = timezone.make_aware(datetime.combine(month_start, time.min))
        end_datetime = timezone.make_aware(datetime.combine(next_month, time.min))

        appointments = Appointment.objects.filter(
            Q(client=request.user.profile) |
            Q(expert_listing__profile=request.user.profile),
            start_at__gte=start_datetime,
            start_at__lt=end_datetime).select_related('client__user','expert_listing__profile__user').order_by('start_at')

        pending_appointments = Appointment.objects.filter(
            expert_listing__profile=request.user.profile,
            status=Appointment.StatusChoice.PE).select_related('client__user', 'expert_listing')

        appointments_by_date = defaultdict(list)

        for appointment in appointments:
            appointment_date = timezone.localtime(appointment.start_at).date()
            appointments_by_date[appointment_date].append(appointment)

        cal = calendar.Calendar(firstweekday=calendar.MONDAY)
        weeks = []

        for week in cal.monthdatescalendar(today.year, today.month):
            week_data = []

            for day in week:
                week_data.append({
                    'date': day,
                    'is_current_month': day.month == today.month,'is_today': day == today,
                    'appointments_api': appointments_by_date.get(day, [])})

            weeks.append(week_data)

        return Response({
            'appointments_api': appointments,'calendar_weeks': weeks,
            'month_name': calendar.month_name[today.month],
            'year': today.year,'pending_appointments':pending_appointments})

class AppointmentAvailabilityAPIView(APIView):
    permission_classes = [IsAuthenticated, HasRequiredDjangoPermission]
    required_permission = 'appointments.add_appointment'

    def get(self, request):
        serializer = AppointmentAvailabilitySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)

        listing = get_object_or_404(ExpertsListing, pk=serializer.validated_data['listing_pk'])
        selected_date = serializer.validated_data['date']

        available_slots = get_available_appointment_slots(listing, selected_date)

        return Response({
            'listing_pk': listing.pk,'date': selected_date,
            'available_slots': [{'value': slot, 'label': label}for slot, label in available_slots]})

class AppointmentDecisionAPIView(APIView):
    permission_classes = [IsAuthenticated, HasRequiredDjangoPermission]
    required_permission = 'appointments.change_appointment'

    def post(self, request, pk):
        appointment = get_object_or_404(
            Appointment,pk=pk,
            expert_listing__profile=request.user.profile,status=Appointment.StatusChoice.PE)

        serializer = AppointmentDecisionSerializer(data=request.data)
        if serializer.is_valid():
            appointment.status = serializer.validated_data['status']
            appointment.save(update_fields=['status', 'updated_at'])

            transaction.on_commit(lambda: enqueue_appointment_decision_email(appointment.pk))

            if appointment.status == Appointment.StatusChoice.C:
                transaction.on_commit(lambda: enqueue_conversation_after_confirmation(appointment.pk))
                messages.success(request, 'Appointment successfully confirmed.')

            else:
                messages.success(request, 'Appointment successfully rejected.')

        return redirect('appointment-list')

class AppointmentDetailAPIView(APIView):
    permission_classes = [IsAuthenticated, HasRequiredDjangoPermission]
    required_permission = 'appointments.view_appointment'
    renderer_classes = [TemplateHTMLRenderer]
    template_name = 'appointments/detail.html'

    def get(self, request, pk):
        appointment = get_object_or_404(
            Appointment.objects.filter(
                Q(client=request.user.profile) |
                Q(expert_listing__profile=request.user.profile)).select_related('client__user','expert_listing__profile__user'),pk=pk)

        is_expert = (appointment.expert_listing is not None and appointment.expert_listing.profile_id == request.user.profile.pk)

        can_decide = (is_expert and appointment.status == Appointment.StatusChoice.PE)

        return Response({'appointment': appointment,'is_expert': is_expert,'can_decide': can_decide})