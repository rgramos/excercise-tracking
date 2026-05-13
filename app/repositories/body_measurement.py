from app.models.body_measurement import BodyMeasurement
from app.repositories.base import AbstractRepository, SQLAlchemyRepository


class AbstractBodyMeasurementRepository(AbstractRepository[BodyMeasurement]):
    pass


class SQLAlchemyBodyMeasurementRepository(
    SQLAlchemyRepository[BodyMeasurement], AbstractBodyMeasurementRepository
):
    model = BodyMeasurement