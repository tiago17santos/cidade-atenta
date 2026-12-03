
from pymongo import ASCENDING, DESCENDING, GEOSPHERE

from core.mongodb import get_database


def create_indexes():
    db = get_database()

    # Usuários
    db.users.create_index(
        [("email", ASCENDING)],
        unique=True
    )

    # Categorias
    db.categories.create_index(
        [("slug", ASCENDING)],
        unique=True
    )

    # Ocorrências
    db.reports.create_index([
        ("user_id", ASCENDING),
        ("created_at", DESCENDING)
    ])

    db.reports.create_index([
        ("status", ASCENDING),
        ("created_at", DESCENDING)
    ])

    db.reports.create_index([
        ("category_id", ASCENDING)
    ])

    db.reports.create_index([
        ("location", GEOSPHERE)
    ])

    # Comentários
    db.comments.create_index([
        ("report_id", ASCENDING),
        ("created_at", DESCENDING)
    ])

    # Histórico
    db.status_history.create_index([
        ("report_id", ASCENDING),
        ("changed_at", DESCENDING)
    ])

    print("Índices criados com sucesso!")
