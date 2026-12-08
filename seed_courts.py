from sqlalchemy.orm import Session

from data import courts
from database import engine
from models import CourtDB

with Session(engine) as session:
    if session.get(CourtDB, 1) is not None:
        print("Terrains déjà présents, rien à faire")
    else:
        for court in courts:
            fields = {key: value for key, value in court.items() if key != "id"}
            session.add(CourtDB(**fields))
        session.commit()
        print(f"{len(courts)} terrains insérés")