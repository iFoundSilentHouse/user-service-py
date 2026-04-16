import jwt
import datetime as dt
from django.conf import settings
from rest_framework import authentication, exceptions
from .models import User, BlacklistedToken


class CustomJWTAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        auth_header = authentication.get_authorization_header(request).split()

        if not auth_header or auth_header[0].lower() != b'bearer':
            return None

        if len(auth_header) == 1:
            raise exceptions.AuthenticationFailed('Токен не предоставлен.')
        elif len(auth_header) > 2:
            raise exceptions.AuthenticationFailed('Заголовок должен содержать "Bearer <token>".')

        token = auth_header[1].decode('utf-8')
        return self._authenticate_credentials(token)

    @staticmethod
    def _authenticate_credentials(token):
        try:
            # ОДИН вызов decode для всех проверок
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])

            # 1. Проверка черного списка
            if BlacklistedToken.objects.filter(token=token).exists():
                raise exceptions.AuthenticationFailed('Токен отозван.')

            # 2. Проверка типа токена (только если ты его передаешь при создании!)
            # Если в токене нет token_type, эта проверка сейчас завалит логин.
            # Пока закомментируй её или добавь в генерацию токена.
            # if payload.get('token_type') != 'access':
            #     raise exceptions.AuthenticationFailed('Неверный тип токена')

            user_id = payload.get('user_id')
            if not user_id:
                raise exceptions.AuthenticationFailed('ID пользователя отсутствует в токене.')

            user = User.objects.get(pk=user_id)

        except jwt.ExpiredSignatureError:
            raise exceptions.AuthenticationFailed('Срок действия токена истек.')
        except jwt.InvalidSignatureError:
            raise exceptions.AuthenticationFailed('Ошибка подписи токена. Проверьте SECRET_KEY.')
        except jwt.InvalidTokenError:
            raise exceptions.AuthenticationFailed('Невалидный токен.')
        except User.DoesNotExist:
            raise exceptions.AuthenticationFailed('Пользователь не найден.')

        if not user.is_active:
            raise exceptions.AuthenticationFailed('Пользователь деактивирован.')

        return (user, token)