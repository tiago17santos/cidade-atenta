from datetime import datetime, timezone

from core.mongodb import get_database


def _collection():
    return get_database().users


def create_user(name, email, password_hash, phone=None, role="citizen"):
    now = datetime.now(timezone.utc)
    doc = {
        "name": name,
        "email": email,
        "password_hash": password_hash,
        "phone": phone,
        "role": role,
        "active": True,
        "created_at": now,
        "updated_at": now,
    }
    _collection().insert_one(doc)  # pode lançar DuplicateKeyError (índice único do e-mail)
    return doc


def get_by_email(email):
    return _collection().find_one({"email": email})


def get_by_id(user_id):
    return _collection().find_one({"_id": user_id})