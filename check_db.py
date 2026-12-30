from sqlalchemy import text

from database import engine

print(engine)
with engine.connect() as conn:
    print(conn.execute(text("SELECT version()")).scalar())
