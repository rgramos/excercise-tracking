from fastapi import APIRouter, Depends, status

from app.dependencies import get_body_measurement_service
from app.schemas.body_measurement import BodyMeasurementCreate, BodyMeasurementOut, BodyMeasurementUpdate
from app.services.body_measurement import BodyMeasurementService

router = APIRouter(prefix="/body-measurements", tags=["Body Measurements"])


@router.get("/", response_model=list[BodyMeasurementOut])
def list_measurements(service: BodyMeasurementService = Depends(get_body_measurement_service)):
    return service.get_all()


@router.get("/{measurement_id}", response_model=BodyMeasurementOut)
def get_measurement(
    measurement_id: int, service: BodyMeasurementService = Depends(get_body_measurement_service)
):
    return service.get_by_id(measurement_id)


@router.post("/", response_model=BodyMeasurementOut, status_code=status.HTTP_201_CREATED)
def create_measurement(
    payload: BodyMeasurementCreate,
    service: BodyMeasurementService = Depends(get_body_measurement_service),
):
    return service.create(payload)


@router.patch("/{measurement_id}", response_model=BodyMeasurementOut)
def update_measurement(
    measurement_id: int,
    payload: BodyMeasurementUpdate,
    service: BodyMeasurementService = Depends(get_body_measurement_service),
):
    return service.update(measurement_id, payload)


@router.delete("/{measurement_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_measurement(
    measurement_id: int, service: BodyMeasurementService = Depends(get_body_measurement_service)
):
    service.delete(measurement_id)