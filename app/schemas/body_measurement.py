from datetime import date as Date

from pydantic import BaseModel


class BodyMeasurementBase(BaseModel):
    date: Date
    weight_kg: float | None = None
    body_fat_pct: float | None = None
    chest_cm: float | None = None
    waist_cm: float | None = None
    hips_cm: float | None = None
    bicep_cm: float | None = None
    thigh_cm: float | None = None
    shoulder_cm: float | None = None
    notes: str | None = None


class BodyMeasurementCreate(BodyMeasurementBase):
    pass


class BodyMeasurementUpdate(BaseModel):
    date: Date | None = None
    weight_kg: float | None = None
    body_fat_pct: float | None = None
    chest_cm: float | None = None
    waist_cm: float | None = None
    hips_cm: float | None = None
    bicep_cm: float | None = None
    thigh_cm: float | None = None
    shoulder_cm: float | None = None
    notes: str | None = None


class BodyMeasurementOut(BodyMeasurementBase):
    id: int

    model_config = {"from_attributes": True}