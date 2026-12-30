from sqlalchemy.orm import Session

from database import engine
from models import CourtDB

INITIAL_COURTS: list[dict] = [
    {
        "name": "Court central",
        "sport": "tennis",
        "surface": "terre battue",
        "price_per_hour": 20.0,
        "indoor": False,
        "padlock_code": "4821",
    },
    {
        "name": "Court 2",
        "sport": "tennis",
        "surface": "dur",
        "price_per_hour": 15.0,
        "indoor": False,
        "padlock_code": "1234",
    },
    {
        "name": "Court couvert",
        "sport": "tennis",
        "surface": "dur",
        "price_per_hour": 25.0,
        "indoor": True,
        "padlock_code": "4567",
    },
    {
        "name": "Padel 1",
        "sport": "padel",
        "surface": "gazon synthétique",
        "price_per_hour": 30.0,
        "indoor": True,
        "padlock_code": "5678",
    },
    {
        "name": "Padel 2",
        "sport": "padel",
        "surface": "gazon synthétique",
        "price_per_hour": 28.0,
        "indoor": False,
        "padlock_code": "6789",
    },
    {
        "name": "Padel panoramique",
        "sport": "padel",
        "surface": "gazon synthétique",
        "price_per_hour": 36.0,
        "indoor": True,
        "padlock_code": "7890",
    },
    {
        "name": "Badminton A",
        "sport": "badminton",
        "surface": "parquet",
        "price_per_hour": 12.5,
        "indoor": True,
        "padlock_code": "8901",
    },
    {
        "name": "Badminton B",
        "sport": "badminton",
        "surface": "parquet",
        "price_per_hour": 12.5,
        "indoor": True,
        "padlock_code": "9012",
    },
]


with Session(engine) as session:
    if session.get(CourtDB, 1) is not None:
        print("Terrains déjà présents, rien à faire")
    else:
        for court in INITIAL_COURTS:
            session.add(CourtDB(**court))
        session.commit()
        print(f"{len(INITIAL_COURTS)} terrains insérés")
