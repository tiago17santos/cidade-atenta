from datetime import datetime, timezone

from pymongo import DESCENDING, ReturnDocument

from core.mongodb import get_database


def _collection():
    return get_database().reports


def create_report(data):
    now = datetime.now(timezone.utc)
    doc = {
        **data,
        "status": "pending",
        "images": [],
        "created_at": now,
        "updated_at": now,
    }
    _collection().insert_one(doc)  # o PyMongo adiciona o _id ao dict
    return doc


def get_report(report_id):
    return _collection().find_one({"_id": report_id})


def list_reports(query, page, page_size):
    collection = _collection()
    total = collection.count_documents(query)
    cursor = (
        collection.find(query)
        .sort("created_at", DESCENDING)
        .skip((page - 1) * page_size)
        .limit(page_size)
    )
    return total, list(cursor)


def update_report(report_id, changes):
    changes["updated_at"] = datetime.now(timezone.utc)
    return _collection().find_one_and_update(
        {"_id": report_id},
        {"$set": changes},
        return_document=ReturnDocument.AFTER,
    )


def delete_report(report_id):
    return _collection().delete_one({"_id": report_id}).deleted_count