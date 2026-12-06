import logging

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.db import transaction
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, DeleteView, UpdateView

from accounts.tasks import send_email_to_user
from accounts.utils import enqueue_welcome_email
from hyperverdict import settings
from hyperverdict.mixins import DisabledFormMixin

logger = logging.getLogger(__name__)
from accounts.forms import RegistrationProfileForm, EditProfileForm, ProfileBaseUserDeleteForm
from accounts.models import ProfileBaseUser, Profile


# Create your views here.
class RegistrationProfileView(CreateView):
    model = ProfileBaseUser
    form_class = RegistrationProfileForm
    template_name = 'accounts/registration.html'
    success_url = reverse_lazy('login')
    def form_valid(self, form):
        user = form.save(commit=False)
        raw_password = form.cleaned_data.get('password')
        if raw_password:
            user.set_password(raw_password)
        response = super().form_valid(form)
        transaction.on_commit(lambda : enqueue_welcome_email(user_id=user.pk))
        messages.success(self.request,message='Account created, Welcome email queued')
        return response


class LoginProfileView(LoginView):
    template_name = 'accounts/login.html'
    success_url = reverse_lazy('home')



class LogoutProfileView(LoginRequiredMixin,LogoutView):
    next_page = reverse_lazy('home')


class DetailsProfileView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model=Profile
    permission_required = 'accounts.view_profile'
    template_name = 'accounts/details.html'

    def get_queryset(self):
        return super().get_queryset().select_related('user')
    

class DeleteProfileView(LoginRequiredMixin,PermissionRequiredMixin,DeleteView):
    model= ProfileBaseUser
    permission_required = 'accounts.delete_profilebaseuser'
    form_class = ProfileBaseUserDeleteForm
    template_name = 'accounts/delete.html'
    success_url = reverse_lazy('home')

    def get_queryset(self):
        query = super().get_queryset()
        query = query.filter(pk=self.request.user.pk)
        return query

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        return self.form_valid(None)


class UpdateProfileView(LoginRequiredMixin,PermissionRequiredMixin,UpdateView):
    model = Profile
    permission_required = 'accounts.change_profile'
    form_class = EditProfileForm
    template_name = 'accounts/edit.html'
    success_url = reverse_lazy('home')

    def get_queryset(self):
        query = super().get_queryset()
        query = query.filter(pk=self.request.user.profile.pk).select_related('user')
        return query








