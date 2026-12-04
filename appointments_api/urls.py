from django.urls import path
from appointments_api.views import (AppointmentDecisionAPIView,
                                    AppointmentDetailAPIView,AppointmentAvailabilityAPIView,
                                    AppointmentCreateAPIView, AppointmentListAPIView)

urlpatterns = [
    path('', AppointmentListAPIView.as_view(), name='appointment-list'),
    path('<int:listing_pk>/create/', AppointmentCreateAPIView.as_view(), name='appointment-create'),
    path('api/availability/', AppointmentAvailabilityAPIView.as_view(), name='appointment-availability'),
    path('<int:pk>/decision/', AppointmentDecisionAPIView.as_view(), name='appointment-decision'),
    path('<int:pk>/detail/', AppointmentDetailAPIView.as_view(), name='appointment-detail'),
]