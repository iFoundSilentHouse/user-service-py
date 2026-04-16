# apps/security/utils.py
import jwt
import datetime as dt
from django.conf import settings


def generate_access_token(user):
    # Убеждаемся, что время жизни токена адекватное (например, 1 час)
    payload = {
        'user_id': user.id,
        'exp': dt.datetime.utcnow() + dt.timedelta(hours=1),
        'iat': dt.datetime.utcnow(),
        'token_type': 'access',  # Добавляем это, чтобы CustomJWTAuthentication был доволен
    }

    # КРИТИЧНО: используем settings.SECRET_KEY
    return jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')