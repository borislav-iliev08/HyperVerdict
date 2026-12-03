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
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.disabled = True
            field.required = False
            field.widget.attrs['readonly'] = 'readonly'

    class DisabledFormMixin:
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            for field in self.fields.values():
                field.disabled = True
                field.required = False
                field.widget.attrs['readonly'] = 'readonly'

        def clean(self):
            return self.cleaned_data