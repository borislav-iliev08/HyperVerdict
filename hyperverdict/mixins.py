from django.contrib.auth.mixins import AccessMixin

from accounts.models import ProfileBaseUser


class IsProfileProfessional(AccessMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.role ==ProfileBaseUser.RoleChoice('Professional'):
            return self.handle_no_permission()
        return super().dispatch(request,*args,**kwargs)

class IsProfileClient(AccessMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.role ==ProfileBaseUser.RoleChoice('Customer'):
            return self.handle_no_permission()
        return super().dispatch(request,*args,**kwargs)


class DisabledFormMixin:
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        for field in self.fields.values():
            field.widget.attrs['disabled'] = 'disabled'
            field.widget.attrs['readonly'] = 'readonly'