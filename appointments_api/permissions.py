from rest_framework.permissions import BasePermission


class HasRequiredDjangoPermission(BasePermission):
    def has_permission(self, request, view):
        permission = getattr(view, 'required_permission', None)

        return bool(permission and request.user.has_perm(permission))