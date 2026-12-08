from sqlalchemy.schema import CreateTable

from database import engine
from models import CourtDB, Base

print(CreateTable(Base.metadata.tables[CourtDB.__tablename__]).compile(engine))