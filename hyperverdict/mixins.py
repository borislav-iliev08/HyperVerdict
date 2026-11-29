from django.contrib.auth.mixins import AccessMixin

from accounts.models import ProfileBaseUser


class IsProfileProfessional(AccessMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.role ==ProfileBaseUser.RoleChoice('Professional'):
            return self.handle_no_permission()
        return super().dispatch(request,*args,**kwargs)
