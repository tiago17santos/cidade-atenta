from datetime import datetime, timedelta, timezone

import jwt
from django.conf import settings


def create_access_token(user_id):
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),   # "subject": quem é o dono do token
        "type": "access",
        "iat": now,            # emitido em
        "exp": now + timedelta(minutes=settings.JWT_ACCESS_MINUTES),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_token(token):
    """Valida assinatura e expiração. Lança jwt.PyJWTError se algo estiver errado."""
    return jwt.decode(
        token,
        settings.JWT_SECRET,
        algorithms=[settings.JWT_ALGORITHM],
        options={"require": ["exp", "sub", "iat"]},
    )