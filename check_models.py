from sqlalchemy.schema import CreateTable

from database import engine
from models import CourtDB

print(CreateTable(CourtDB.__table__).compile(engine))