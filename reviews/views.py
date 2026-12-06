from django.contrib.auth.mixins import LoginRequiredMixin,PermissionRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, UpdateView, CreateView, DeleteView
from experts.models import ExpertsListing
from reviews.forms import ReviewEditForm, ReviewCreateForm, ReviewDeleteForm
from reviews.models import Review


# Create your views here.
class ReviewListView(ListView):
    model = Review
    paginate_by = 10
    paginate_orphans = 4
    template_name = 'review/list.html'

    def get_queryset(self):
        query = super().get_queryset()
        search_query = self.request.GET.get('q', '').strip()
        if search_query:
            query = query.filter(title__icontains=search_query)
        flagged = self.request.GET.get('flagged', '')


        if flagged == 'flagged':
            query = query.filter(is_flagged=True)
        elif flagged != 'all':
            query = query.filter(is_flagged=False)

        return query.order_by('-created_at')




class ReviewDetailsView(LoginRequiredMixin,PermissionRequiredMixin,DetailView):
    model = Review
    template_name = 'review/details.html'
    permission_required = 'reviews.view_review'


class ReviewEditView(LoginRequiredMixin,PermissionRequiredMixin,UpdateView):
    model = Review
    template_name = 'review/edit.html'
    permission_required = 'reviews.change_review'
    form_class = ReviewEditForm

    def get_success_url(self):
        return reverse_lazy('review-details', kwargs={'pk': self.object.pk})

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(author=self.request.user.profile)
            .select_related('author')
        )


class ReviewCreateView(LoginRequiredMixin,PermissionRequiredMixin,CreateView):
    model = Review
    form_class = ReviewCreateForm
    template_name = 'review/create.html'
    permission_required = 'reviews.add_review'
    success_url = reverse_lazy('review-list')


    def form_valid(self, form):
        saved_listing = get_object_or_404(ExpertsListing,pk=self.kwargs['pk'])

        form.instance.author = self.request.user.profile
        form.instance.experts_listing = saved_listing

        response = super().form_valid(form)

        self.request.session.pop('review_listing_pk', None)

        return response

    def dispatch(self, request, *args, **kwargs):
        expected_pk = request.session.get('review_listing_pk')
        current_pk = kwargs['pk']

        if expected_pk is None or str(expected_pk) != str(current_pk):
            raise PermissionDenied

        return super().dispatch(request, *args, **kwargs)



class ReviewDeleteView(LoginRequiredMixin,PermissionRequiredMixin ,DeleteView):
    model = Review
    form_class = ReviewDeleteForm
    context_object_name = 'review'
    template_name = 'review/delete.html'
    permission_required = 'reviews.delete_review'
    success_url = reverse_lazy('review-list')

    def get_queryset(self):
        return super().get_queryset().filter(author=self.request.user.profile).select_related('author')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        return self.form_valid(None)

