from sqlalchemy import String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class CourtDB(Base):
    __tablename__ = "courts"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    sport: Mapped[str] = mapped_column(String(20))
    surface: Mapped[str] = mapped_column(String(50))
    price_per_hour: Mapped[float]
    indoor: Mapped[bool]
    padlock_code: Mapped[str] = mapped_column(String(10))