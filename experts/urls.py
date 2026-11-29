from django.urls import path

from experts.forms import ExpertsListingsEditForm
from experts.views import ExpertsListingListView, ExpertsListingCreateView, ExpertsListingDetailView, \
    ExpertsListingDeleteView, ExpertsListingUpdateView

urlpatterns=[
    path('',ExpertsListingListView.as_view(),name='listing'),
    path('create/',ExpertsListingCreateView.as_view(),name='expert-create'),
    path('<int:pk>/',ExpertsListingDetailView.as_view(),name='expert-details'),
    path('<int:pk>/delete/',ExpertsListingDeleteView.as_view(),name='expert-delete'),
    path('<int:pk>/edit/',ExpertsListingUpdateView.as_view(),name='expert-edit'),


]
