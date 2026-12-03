from django.urls import path

from experts.forms import ExpertsListingsEditForm
from experts.views import ExpertsListingListView, ExpertsListingCreateView, ExpertsListingDetailView, \
    ExpertsListingDeleteView, ExpertsListingUpdateView, ListingVerifyListView, ListingVerifyDetailView

urlpatterns=[
    path('',ExpertsListingListView.as_view(),name='listing'),
    path('verify/', ListingVerifyListView.as_view(), name='expert-verify-list'),
    path('verify/<int:pk>/',ListingVerifyDetailView.as_view(),name='expert-verify-details'),
    path('create/',ExpertsListingCreateView.as_view(),name='expert-create'),
    path('<int:pk>/',ExpertsListingDetailView.as_view(),name='expert-details'),
    path('delete/<int:pk>/',ExpertsListingDeleteView.as_view(),name='expert-delete'),
    path('edit/<int:pk>/',ExpertsListingUpdateView.as_view(),name='expert-edit'),


]
