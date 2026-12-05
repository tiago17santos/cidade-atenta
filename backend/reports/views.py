from rest_framework import status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from core.utils import serialize_doc, to_object_id
from reports import repository
from reports.serializers import (
    REPORT_STATUSES,
    ReportCreateSerializer,
    ReportWriteSerializer,
)

MAX_PAGE_SIZE = 50


def _int_param(request, name, default, maximum=None):
    try:
        value = int(request.query_params.get(name, default))
    except ValueError:
        value = default
    value = max(value, 1)
    return min(value, maximum) if maximum else value


def _parse_id(raw_id):
    oid = to_object_id(raw_id)
    if oid is None:
        raise ValidationError({"detail": "ID inválido."})
    return oid


class ReportListCreateView(APIView):
    def get(self, request):
        page = _int_param(request, "page", 1)
        page_size = _int_param(request, "page_size", 10, MAX_PAGE_SIZE)

        query = {}

        status_param = request.query_params.get("status")
        if status_param:
            if status_param not in REPORT_STATUSES:
                raise ValidationError({"status": "Status inválido."})
            query["status"] = status_param

        for param in ("category_id", "user_id"):
            raw = request.query_params.get(param)
            if raw:
                query[param] = _parse_id(raw)

        total, reports = repository.list_reports(query, page, page_size)

        return Response({
            "count": total,
            "page": page,
            "page_size": page_size,
            "results": [serialize_doc(r) for r in reports],
        })

    def post(self, request):
        serializer = ReportCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        report = repository.create_report(dict(serializer.validated_data))
        return Response(serialize_doc(report), status=status.HTTP_201_CREATED)


class ReportDetailView(APIView):
    def get(self, request, report_id):
        report = repository.get_report(_parse_id(report_id))
        if report is None:
            raise NotFound("Denúncia não encontrada.")
        return Response(serialize_doc(report))

    def patch(self, request, report_id):
        oid = _parse_id(report_id)

        serializer = ReportWriteSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        if not serializer.validated_data:
            raise ValidationError({"detail": "Nenhum campo para atualizar."})

        report = repository.update_report(oid, dict(serializer.validated_data))
        if report is None:
            raise NotFound("Denúncia não encontrada.")
        return Response(serialize_doc(report))

    def delete(self, request, report_id):
        deleted = repository.delete_report(_parse_id(report_id))
        if not deleted:
            raise NotFound("Denúncia não encontrada.")
        return Response(status=status.HTTP_204_NO_CONTENT)