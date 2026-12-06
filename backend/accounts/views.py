from django.contrib.auth.hashers import make_password
from pymongo.errors import DuplicateKeyError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts import repository
from accounts.serializers import RegisterSerializer
from core.utils import serialize_doc

PUBLIC_USER_FIELDS = ("id", "name", "email", "phone", "role", "created_at")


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