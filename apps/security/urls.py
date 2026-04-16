from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    RegisterView, LoginView, LogoutView, UserMeView,
    RoleViewSet, ResourceViewSet, ActionViewSet, PermissionViewSet
)

router = DefaultRouter()
router.register(r'roles', RoleViewSet)
router.register(r'resources', ResourceViewSet)
router.register(r'actions', ActionViewSet)
router.register(r'permissions', PermissionViewSet)

urlpatterns = [
    # Auth
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/logout/', LogoutView.as_view(), name='logout'),
    path('users/me/', UserMeView.as_view(), name='user-me'),

    # RBAC Admin API
    path('admin-mgmt/', include(router.urls)),
]