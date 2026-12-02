from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Prefetch, Q
from django.http import HttpResponseRedirect
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.db import transaction
from experts.forms import ExpertsListingsCreateForm, ExpertsListingsEditForm, ExpertsListingDeleteForm
from experts.models import ExpertsListing
from reviews.models import Review
from experts.utils import enqueue_listing_email
from hyperverdict.mixins import IsProfileProfessional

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
            .annotate(review_count=Count('reviews', distinct=True))
            .prefetch_related(Prefetch(
                'reviews',
                queryset=Review.objects.select_related('author__user').order_by('-created_at', '-pk')[:5],
                to_attr='latest_reviews',
            ))
        )

        search_query = self.request.GET.get('q', '').strip()
        selected_category = self.request.GET.get('category', '').strip()

        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) |
                Q(profile__user__first_name__icontains=search_query) |
                Q(profile__user__last_name__icontains=search_query)
            )

        if selected_category:
            queryset = queryset.filter(
                specialization__category__iexact=selected_category
            ).distinct()

        return queryset.order_by('-created_at', 'pk')


class ExpertsListingCreateView(LoginRequiredMixin,IsProfileProfessional,CreateView):
    model =ExpertsListing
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




class ExpertsListingUpdateView(LoginRequiredMixin,UpdateView):
    model = ExpertsListing
    form_class =ExpertsListingsEditForm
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

class ExpertsListingDeleteView(LoginRequiredMixin,DeleteView):
    model = ExpertsListing
    context_object_name = 'listing'
    form_class = ExpertsListingDeleteForm
    template_name = 'experts/delete.html'
    success_url = reverse_lazy('listing')
    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(profile__user=self.request.user)
            .select_related('profile')
        )

class ExpertsListingDetailView(LoginRequiredMixin,DetailView):
    model = ExpertsListing
    context_object_name = 'listing'
    template_name = 'experts/details.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        self.request.session['review_listing_pk'] = self.object.pk
        return context

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .select_related('profile__user')
            .prefetch_related(
                'specialization',
                Prefetch(
                    'reviews',
                    queryset=Review.objects.select_related('author__user').order_by('-created_at', '-pk')[:5],
                    to_attr='latest_reviews',
                ),
            )
            .annotate(review_count=Count('reviews', distinct=True))
        )



