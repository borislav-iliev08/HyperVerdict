from django.urls import path

from reviews.views import ReviewListView, ReviewDetailsView, ReviewEditView, ReviewCreateView, ReviewDeleteView

urlpatterns=[
    path('',ReviewListView.as_view(),name='review-list'),
    path('create/<int:pk>/',ReviewCreateView.as_view(),name='review-create'),
    path('details/<int:pk>/',ReviewDetailsView.as_view(),name='review-details'),
    path('edit/<int:pk>/',ReviewEditView.as_view(),name='review-edit'),
    path('delete/<int:pk>/',ReviewDeleteView.as_view(),name='review-delete'),




]
