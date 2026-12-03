from datetime import datetime, timezone

from django.utils.text import slugify

from core.mongodb import get_database

INITIAL_CATEGORIES = [
    ("Buracos em vias públicas", "Buracos e danos no asfalto das vias"),
    ("Iluminação pública", "Postes apagados ou com defeito"),
    ("Semáforos danificados", "Semáforos apagados, travados ou com defeito"),
    ("Descarte irregular de lixo", "Lixo e entulho descartados em locais indevidos"),
    ("Alagamentos", "Pontos de alagamento e drenagem deficiente"),
    ("Calçadas danificadas", "Calçadas quebradas ou que impedem a passagem"),
    ("Vazamentos e saneamento", "Vazamentos de água, esgoto a céu aberto e afins"),
]


def seed_categories():
    db = get_database()
    now = datetime.now(timezone.utc)
    inserted = 0
    existing = 0

    for name, description in INITIAL_CATEGORIES:
        slug = slugify(name)

        result = db.categories.update_one(
            {"slug": slug},
            {
                "$setOnInsert": {
                    "name": name,
                    "description": description,
                    "slug": slug,
                    "active": True,
                    "created_at": now,
                }
            },
            upsert=True,
        )

        if result.upserted_id:
            inserted += 1
        else:
            existing += 1

    print(f"Categorias inseridas: {inserted} | já existiam: {existing}")