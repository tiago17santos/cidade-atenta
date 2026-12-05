from rest_framework  import serializers

from core.mongodb import get_database
from core.utils import to_object_id

REPORT_STATUSES = ["pending", "in_analysis", "in_progress", "resolved", "rejected"]


class LocationSerializer(serializers.Serializer):
    type = serializers.ChoiceField(choices=["Point"], default="Point")
    coordinates = serializers.ListField(
        child=serializers.FloatField(), min_length=2, max_length=2
    )

    def validate_coordinates(self, value):
        longitude, latitude = value  # GeoJSON: longitude primeiro
        if not (-180 <= longitude <= 180 and -90 <= latitude <= 90):
            raise serializers.ValidationError(
                "Coordenadas fora do intervalo válido [longitude, latitude]."
            )
        return value


class AddressSerializer(serializers.Serializer):
    street = serializers.CharField(max_length=150, required=False, allow_blank=True)
    number = serializers.CharField(max_length=20, required=False, allow_blank=True)
    neighborhood = serializers.CharField(max_length=100, required=False, allow_blank=True)
    city = serializers.CharField(max_length=100, required=False, allow_blank=True)
    state = serializers.CharField(max_length=2, required=False, allow_blank=True)


class ReportWriteSerializer(serializers.Serializer):
    """Campos que o cidadão pode informar ou editar."""

    title = serializers.CharField(max_length=150)
    description = serializers.CharField(max_length=2000)
    category_id = serializers.CharField()
    location = LocationSerializer()
    address = AddressSerializer(required=False)

    def validate_category_id(self, value):
        oid = to_object_id(value)
        if oid is None:
            raise serializers.ValidationError("ID de categoria inválido.")

        exists = get_database().categories.find_one(
            {"_id": oid, "active": True}, {"_id": 1}
        )
        if not exists:
            raise serializers.ValidationError("Categoria não encontrada ou inativa.")
        return oid  # devolve ObjectId, pronto para gravar


class ReportCreateSerializer(ReportWriteSerializer):
    # TEMPORÁRIO: na fase de autenticação isso sai e passa a vir do token (request.user)
    user_id = serializers.CharField()

    def validate_user_id(self, value):
        oid = to_object_id(value)
        if oid is None:
            raise serializers.ValidationError("ID de usuário inválido.")
        return oid