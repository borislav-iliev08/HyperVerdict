from smtplib import SMTPException

from django.conf import settings
from django.contrib import messages
from django.core.mail import EmailMessage
from django.db.models import Avg, Count, Q
from django.urls import reverse_lazy
from django.views.generic import FormView, TemplateView

from experts.models import ExpertsListing
from hyperverdict.forms import ContactForm
from reviews.models import Review


class CommonHomeView(TemplateView):
    template_name = 'common/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        public_ratings = Q(reviews__is_flagged=False)
        context['top_experts'] = (
            ExpertsListing.objects
            .select_related('profile__user')
            .prefetch_related('specialization')
            .annotate(
                average_rating=Avg('reviews__rating', filter=public_ratings),
                review_count=Count('reviews', filter=public_ratings, distinct=True),
            )
            .filter(review_count__gt=0)
            .order_by('-average_rating', '-review_count', 'pk')[:5]
        )
        context['latest_reviews'] = (
            Review.objects
            .filter(is_flagged=False)
            .select_related('author__user', 'experts_listing__profile__user')
            .order_by('-created_at', '-pk')[:5]
        )
        return context


class AboutView(TemplateView):
    template_name = 'common/about.html'


class ContactView(FormView):
    template_name = 'common/contact.html'
    form_class = ContactForm
    success_url = reverse_lazy('contact')

    def get_contact_email(self):
        return getattr(settings, 'CONTACT_EMAIL', '')

    def contact_form_is_available(self):
        return bool(
            self.get_contact_email()
            and settings.EMAIL_HOST
            and settings.DEFAULT_FROM_EMAIL
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['contact_email'] = self.get_contact_email()
        context['contact_form_available'] = self.contact_form_is_available()
        context['github_repository_url'] = 'https://github.com/borislav-iliev08/HyperVerdict'
        return context

    def form_valid(self, form):
        if not self.contact_form_is_available():
            form.add_error(None, 'The contact form is not configured in this environment yet.')
            return self.form_invalid(form)

        try:
            EmailMessage(
                subject=f"HyperVerdict contact: {form.cleaned_data['subject']}",
                body=(
                    f"Name: {form.cleaned_data['name']}\n"
                    f"Email: {form.cleaned_data['email']}\n\n"
                    f"{form.cleaned_data['message']}"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[self.get_contact_email()],
                reply_to=[form.cleaned_data['email']],
            ).send(fail_silently=False)
        except (OSError, SMTPException):
            form.add_error(None, 'Your message could not be sent right now. Please try again later.')
            return self.form_invalid(form)

        messages.success(self.request, 'Thanks for getting in touch. Your message has been sent.')
        return super().form_valid(form)
