from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin, PermissionRequiredMixin
from django.db.models import Avg, Count, Prefetch, Q
from django.db import transaction
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from experts.forms import ExpertsListingsCreateForm, ExpertsListingsEditForm, ExpertsListingDeleteForm
from experts.models import ExpertsListing
from reviews.models import Review
from experts.utils import enqueue_listing_email, enqueue_verify_email

# Create your views here.
class ExpertsListingListView(ListView):
    model = ExpertsListing
    context_object_name = 'experts_listing'
    template_name = 'experts/listing.html'
    paginate_by = 10
    paginate_orphans = 5

    def get_queryset(self):
        queryset = (
            super()
            .get_queryset()
            .select_related('profile__user')
            .prefetch_related('specialization')
            .annotate(review_count=Count('reviews',distinct=True,),
                average_rating=Avg('reviews__rating'),).prefetch_related(Prefetch(
                'reviews',
                queryset=Review.objects.select_related('author__user').order_by('-created_at', '-pk')[:5],
                to_attr='latest_reviews',)))

        search_query = self.request.GET.get('q', '').strip()
        selected_category = self.request.GET.get('category', '').strip()

        if search_query:
            queryset = queryset.filter(Q(title__icontains=search_query) |
                Q(profile__user__first_name__icontains=search_query) |
                Q(profile__user__last_name__icontains=search_query))

        if selected_category:
            queryset = queryset.filter(specialization__category__iexact=selected_category).distinct()

        return queryset.order_by('-created_at', 'pk')


class ExpertsListingCreateView(LoginRequiredMixin,PermissionRequiredMixin,CreateView):
    model =ExpertsListing
    permission_required = 'experts.add_expertslisting'
    form_class = ExpertsListingsCreateForm

    template_name = 'experts/create.html'
    success_url = reverse_lazy('listing')
    def form_valid(self, form):
        listing = form.save(commit=False)
        listing.profile = self.request.user.profile
        listing.save()
        self.object = listing
        form.save_m2m()
        transaction.on_commit(lambda: enqueue_listing_email(listing_id=listing.pk))

        return HttpResponseRedirect(self.get_success_url())




class ExpertsListingUpdateView(LoginRequiredMixin,PermissionRequiredMixin,UpdateView):
    model = ExpertsListing
    form_class =ExpertsListingsEditForm
    permission_required = 'experts.change_expertslisting'
    context_object_name = 'listing'
    template_name = 'experts/edit.html'
    success_url = reverse_lazy('listing')
    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(profile__user=self.request.user)
            .select_related('profile')
        )

class ExpertsListingDeleteView(LoginRequiredMixin,PermissionRequiredMixin,DeleteView):
    model = ExpertsListing
    context_object_name = 'listing'
    form_class = ExpertsListingDeleteForm
    permission_required = 'experts.delete_expertslisting'
    template_name = 'experts/delete.html'
    success_url = reverse_lazy('listing')

    def get_queryset(self):
        return (super().get_queryset().filter(profile__user=self.request.user).select_related('profile'))

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        return self.form_valid(None)

class ExpertsListingDetailView(LoginRequiredMixin,PermissionRequiredMixin,DetailView):
    model = ExpertsListing
    context_object_name = 'listing'
    permission_required = 'experts.view_expertslisting'
    template_name = 'experts/details.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        self.request.session['review_listing_pk'] = self.object.pk
        return context

    def get_queryset(self):
        query = super().get_queryset()
        query = query.select_related('profile__user').prefetch_related('specialization')

        query = query.prefetch_related(Prefetch('reviews',
            queryset=Review.objects.select_related('author__user').order_by('-created_at', '-pk')[:5],
            to_attr='latest_reviews',))
        query = query.annotate(review_count=Count('reviews'), average_rating=Avg('reviews__rating'))

        return query






class ListingVerifyListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = ExpertsListing
    template_name = 'experts/verify_list.html'
    context_object_name = 'listing_list'
    paginate_by = 10
    paginate_orphans = 5

    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser

    def get_queryset(self):
        return ExpertsListing.objects.select_related('profile__user').order_by('-created_at', 'pk').filter(is_verified=False)

class ListingVerifyDetailView(LoginRequiredMixin,UserPassesTestMixin,DetailView):
    model = ExpertsListing
    context_object_name = 'listing'
    template_name = 'experts/verify_detail.html'

    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser

    def get_queryset(self):
        return super().get_queryset().select_related('profile__user').prefetch_related('specialization')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        proof_name = self.object.proof_of_education.name if self.object.proof_of_education else ''
        proof_extension = proof_name.rsplit('.', 1)[-1].lower() if '.' in proof_name else ''
        context['proof_is_pdf'] = proof_extension == 'pdf'
        context['proof_is_image'] = proof_extension in {'jpg', 'jpeg', 'png'}
        return context

    def post(self, request, *args, **kwargs):
        with transaction.atomic():
            listing = get_object_or_404(
                ExpertsListing.objects.select_for_update(),
                pk=kwargs['pk'],
            )
            if not listing.is_verified:
                listing.is_verified = True
                listing.save(update_fields=['is_verified'])
                transaction.on_commit(lambda: enqueue_verify_email(listing_id=listing.pk))
        return redirect('expert-verify-list')
