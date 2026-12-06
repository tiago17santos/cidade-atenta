from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password

from pymongo.errors import DuplicateKeyError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts import repository
from accounts.throttles import LoginRateThrottle
from accounts.tokens import create_access_token
from accounts.serializers import LoginSerializer, RegisterSerializer

from core.utils import serialize_doc

PUBLIC_USER_FIELDS = ("id", "name", "email", "phone", "role", "created_at")

# Hash falso, usado para gastar o mesmo tempo quando o e-mail não existe
DUMMY_HASH = make_password("senha-falsa-para-igualar-tempo")

INVALID_CREDENTIALS = {"detail": "E-mail ou senha inválidos."}

def public_user(doc):
    """Só devolve campos seguros. Nunca o password_hash."""
    data = serialize_doc(doc)
    return {field: data.get(field) for field in PUBLIC_USER_FIELDS}


class RegisterView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            user = repository.create_user(
                name=data["name"],
                email=data["email"],
                password_hash=make_password(data["password"]),
                phone=data.get("phone"),
            )
        except DuplicateKeyError:
            return Response(
                {"email": ["Este e-mail já está cadastrado."]},
                status=status.HTTP_409_CONFLICT,
            )

        return Response(public_user(user), status=status.HTTP_201_CREATED)

class LoginView(APIView):
    authentication_classes = []
    permission_classes = []
    throttle_classes = [LoginRateThrottle]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]

        user = repository.get_by_email(email)

        if user is None:
            check_password(password, DUMMY_HASH)
            return Response(INVALID_CREDENTIALS, status=status.HTTP_401_UNAUTHORIZED)

        password_ok = check_password(password, user["password_hash"])
        if not password_ok or not user.get("active", False):
            return Response(INVALID_CREDENTIALS, status=status.HTTP_401_UNAUTHORIZED)

        return Response({
            "access_token": create_access_token(user["_id"]),
            "token_type": "Bearer",
            "expires_in": settings.JWT_ACCESS_MINUTES * 60,
            "user": public_user(user),
        })

class MeView(APIView):
    def get(self, request):
        return Response(public_user(request.user.doc))