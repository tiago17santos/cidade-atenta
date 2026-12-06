from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers


class RegisterSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, min_length=8, max_length=128)
    phone = serializers.RegexField(
        r"^\d{10,11}$",
        required=False,
        allow_null=True,
        error_messages={"invalid": "Informe só números, com DDD (10 ou 11 dígitos)."},
    )

    def validate_name(self, value):
        return value.strip()

    def validate_email(self, value):
        return value.strip().lower()  # normaliza para o índice único funcionar

    def validate_password(self, value):
        validate_password(value)  # regras do AUTH_PASSWORD_VALIDATORS do settings
        return value

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate_email(self, value):
        return value.strip().lower()