from datetime import datetime

from bson import ObjectId
from bson.errors import InvalidId


def to_object_id(value):
    """Converte str em ObjectId. Retorna None se for inválido."""
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        return None


def _convert(value):
    if isinstance(value, ObjectId):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, dict):
        return {k: _convert(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_convert(v) for v in value]
    return value


def serialize_doc(doc):
    """Prepara um documento do Mongo para virar JSON."""
    if doc is None:
        return None
    return {("id" if k == "_id" else k): _convert(v) for k, v in doc.items()}