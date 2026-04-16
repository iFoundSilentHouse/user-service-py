from rest_framework import permissions
from .models import Permission

class IsAuthorizedForResource(permissions.BasePermission):
    """
    Проверяет, есть ли у пользователя роль, дающая право
    на выполнение Action над Resource.
    """

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        if request.user.is_superuser:
            return True

        required_resource = getattr(view, 'required_resource', None)
        required_action = getattr(view, 'required_action', 'READ')

        # Проверяем, есть ли разрешение для любой из ролей пользователя
        return Permission.objects.filter(
            role__in=request.user.roles.all(),  # Используем .roles.all()
            resource__name=required_resource,
            action__name=required_action
        ).exists()

class IsSuperAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_superuser)