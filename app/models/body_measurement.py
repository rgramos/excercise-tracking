from datetime import date

from sqlalchemy import Date, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class BodyMeasurement(Base):
    __tablename__ = "body_measurements"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    weight_kg: Mapped[float | None] = mapped_column()
    body_fat_pct: Mapped[float | None] = mapped_column()
    chest_cm: Mapped[float | None] = mapped_column()
    waist_cm: Mapped[float | None] = mapped_column()
    hips_cm: Mapped[float | None] = mapped_column()
    bicep_cm: Mapped[float | None] = mapped_column()
    thigh_cm: Mapped[float | None] = mapped_column()
    shoulder_cm: Mapped[float | None] = mapped_column()
    notes: Mapped[str | None] = mapped_column(Text)