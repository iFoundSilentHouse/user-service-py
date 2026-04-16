from datetime import datetime
from django.utils import timezone

import jwt
from django.conf import settings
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
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return Response(status=status.HTTP_400_BAD_REQUEST)

        token = auth_header.split(' ')[1]

        # Нам нужно достать дату истечения из токена,
        # чтобы знать, как долго его держать в черном списке
        try:
            # Если у тебя есть функция декодирования (например, в authentication.py)
            # Допустим, она возвращает payload
            from .authentication import decode_access_token
            payload = decode_access_token(token)
            expires_at = datetime.fromtimestamp(payload['exp'], tz=timezone.now())
        except Exception:
            # Фолбэк: если не удалось декодировать, ставим +24 часа (или по вкусу)
            expires_at = timezone.now() + timezone.timedelta(hours=24)

        # Передаем обязательные поля в defaults
        BlacklistedToken.objects.get_or_create(
            token=token,
            user=request.user,  # Теперь user_id не будет null
            defaults={'expires_at': expires_at}  # Теперь expires_at не будет null
        )

        return Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)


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
        auth_header = request.headers.get('Authorization')
        token = auth_header.split(' ')[1]

        # Декодируем токен, чтобы узнать, когда он протухнет
        decoded_token = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        exp_timestamp = decoded_token.get('exp')
        expires_at = datetime.fromtimestamp(exp_timestamp, tz=timezone.now())

        # Теперь передаем все нужные поля
        BlacklistedToken.objects.get_or_create(
            token=token,
            user=request.user,  # Передаем юзера (он тоже обязателен!)
            defaults={'expires_at': expires_at}
        )

        user = request.user
        user.is_active = False
        user.save()

        return Response({"detail": "Аккаунт деактивирован"}, status=status.HTTP_204_NO_CONTENT)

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