from app.exceptions import NotFoundError
from app.models.body_measurement import BodyMeasurement
from app.repositories.body_measurement import AbstractBodyMeasurementRepository
from app.schemas.body_measurement import BodyMeasurementCreate, BodyMeasurementUpdate


class BodyMeasurementService:
    def __init__(self, repository: AbstractBodyMeasurementRepository) -> None:
        self._repo = repository

    def get_all(self) -> list[BodyMeasurement]:
        return self._repo.list_all()

    def get_by_id(self, measurement_id: int) -> BodyMeasurement:
        measurement = self._repo.get_by_id(measurement_id)
        if measurement is None:
            raise NotFoundError("BodyMeasurement", measurement_id)
        return measurement

    def create(self, data: BodyMeasurementCreate) -> BodyMeasurement:
        return self._repo.save(BodyMeasurement(**data.model_dump()))

    def update(self, measurement_id: int, data: BodyMeasurementUpdate) -> BodyMeasurement:
        measurement = self.get_by_id(measurement_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(measurement, field, value)
        return self._repo.save(measurement)

    def delete(self, measurement_id: int) -> None:
        measurement = self.get_by_id(measurement_id)
        self._repo.delete(measurement)