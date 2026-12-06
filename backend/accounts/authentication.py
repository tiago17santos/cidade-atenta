import jwt
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed

from accounts import repository
from accounts.tokens import decode_token
from core.utils import to_object_id


class MongoUser:
    """Usuário autenticado. Não é o User do ORM do Django: vem da collection users."""

    is_authenticated = True
    is_anonymous = False

    def __init__(self, doc):
        self.doc = doc
        self.id = doc["_id"]
        self.name = doc["name"]
        self.email = doc["email"]
        self.role = doc["role"]

    @property
    def is_admin(self):
        return self.role == "admin"


class JWTAuthentication(BaseAuthentication):
    keyword = "Bearer"

    def authenticate(self, request):
        parts = get_authorization_header(request).split()

        # Sem header, ou esquema diferente: segue como anônimo.
        # Quem decide se isso basta é a classe de permissão.
        if not parts or parts[0].lower() != self.keyword.lower().encode():
            return None

        if len(parts) != 2:
            raise AuthenticationFailed("Cabeçalho Authorization inválido.")

        try:
            token = parts[1].decode()
        except UnicodeError:
            raise AuthenticationFailed("Cabeçalho Authorization inválido.")

        try:
            payload = decode_token(token)
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed("Token expirado.")
        except jwt.PyJWTError:
            raise AuthenticationFailed("Token inválido.")

        if payload.get("type") != "access":
            raise AuthenticationFailed("Token inválido.")

        user_id = to_object_id(payload["sub"])
        user = repository.get_by_id(user_id) if user_id else None

        if user is None or not user.get("active", False):
            raise AuthenticationFailed("Usuário não encontrado ou inativo.")

        return (MongoUser(user), payload)

    def authenticate_header(self, request):
        return self.keyword