from rest_framework import status, generics, permissions, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from .permissions import IsSuperAdmin
from .serializers import (
    UserRegistrationSerializer,
    LoginSerializer,
    UserProfileUpdateSerializer,
    RoleSerializer, ResourceSerializer,
    ActionSerializer, PermissionSerializer
)
from .models import BlacklistedToken, Role, Resource, Action, Permission
from .utils import generate_access_token  # Предположим, вынесли в utils.py


# 1. Регистрация
class RegisterView(generics.CreateAPIView):
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]


# 2. Логин
class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']

        token = generate_access_token(user)

        return Response({
            'access': token,
            'user': {
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name
            }
        }, status=status.HTTP_200_OK)


# 3. Логаут
class LogoutView(APIView):
    # Требует аутентификации (наш CustomJWTAuthentication)
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        # request.auth содержит токен, который передал CustomJWTAuthentication
        token = request.auth
        if token:
            BlacklistedToken.objects.get_or_create(token=token)
            return Response({"detail": "Успешный выход."}, status=status.HTTP_200_OK)
        return Response({"detail": "Токен не найден."}, status=status.HTTP_400_BAD_REQUEST)


# 4. Профиль (PATCH и DELETE)
class UserMeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

    def patch(self, request):
        user = self.get_object()
        serializer = UserProfileUpdateSerializer(user, data=request.data, partial=True, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request):
        user = self.get_object()
        token = request.auth

        # Мягкое удаление
        user.is_active = False
        user.save()

        # Инвалидация текущего токена
        if token:
            BlacklistedToken.objects.get_or_create(token=token)

        return Response({"detail": "Аккаунт деактивирован."}, status=status.HTTP_204_NO_CONTENT)

class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsSuperAdmin]

class ResourceViewSet(viewsets.ModelViewSet):
    queryset = Resource.objects.all()
    serializer_class = ResourceSerializer
    permission_classes = [IsSuperAdmin]

class ActionViewSet(viewsets.ModelViewSet):
    queryset = Action.objects.all()
    serializer_class = ActionSerializer
    permission_classes = [IsSuperAdmin]

class PermissionViewSet(viewsets.ModelViewSet):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [IsSuperAdmin]