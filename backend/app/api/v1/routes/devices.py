from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.v1.routes.auth import get_current_admin, get_current_user
from app.db.models_network import Camera, Sensor
from app.db.session import get_db
from app.schemas_network import (
    CameraCreate,
    CameraRead,
    SensorCreate,
    SensorRead,
)

router = APIRouter()


# Cameras


@router.post("/cameras", response_model=CameraRead, status_code=status.HTTP_201_CREATED)
def create_camera(
    camera_in: CameraCreate,
    db: Session = Depends(get_db),
    _: "User" = Depends(get_current_admin),  # type: ignore[name-defined]
):
    camera = Camera(**camera_in.model_dump())
    db.add(camera)
    db.commit()
    db.refresh(camera)
    return camera


@router.get("/cameras", response_model=List[CameraRead])
def list_cameras(
    db: Session = Depends(get_db),
    _: "User" = Depends(get_current_user),  # type: ignore[name-defined]
):
    return db.query(Camera).all()


@router.get("/cameras/{camera_id}", response_model=CameraRead)
def get_camera(
    camera_id: UUID,
    db: Session = Depends(get_db),
    _: "User" = Depends(get_current_user),  # type: ignore[name-defined]
):
    camera = db.query(Camera).filter(Camera.camera_id == camera_id).first()
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    return camera


@router.delete("/cameras/{camera_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_camera(
    camera_id: UUID,
    db: Session = Depends(get_db),
    _: "User" = Depends(get_current_admin),  # type: ignore[name-defined]
):
    camera = db.query(Camera).filter(Camera.camera_id == camera_id).first()
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    db.delete(camera)
    db.commit()


# Sensors


@router.post("/sensors", response_model=SensorRead, status_code=status.HTTP_201_CREATED)
def create_sensor(
    sensor_in: SensorCreate,
    db: Session = Depends(get_db),
    _: "User" = Depends(get_current_admin),  # type: ignore[name-defined]
):
    sensor = Sensor(**sensor_in.model_dump())
    db.add(sensor)
    db.commit()
    db.refresh(sensor)
    return sensor


@router.get("/sensors", response_model=List[SensorRead])
def list_sensors(
    db: Session = Depends(get_db),
    _: "User" = Depends(get_current_user),  # type: ignore[name-defined]
):
    return db.query(Sensor).all()


@router.get("/sensors/{sensor_id}", response_model=SensorRead)
def get_sensor(
    sensor_id: UUID,
    db: Session = Depends(get_db),
    _: "User" = Depends(get_current_user),  # type: ignore[name-defined]
):
    sensor = db.query(Sensor).filter(Sensor.sensor_id == sensor_id).first()
    if not sensor:
        raise HTTPException(status_code=404, detail="Sensor not found")
    return sensor


@router.delete("/sensors/{sensor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_sensor(
    sensor_id: UUID,
    db: Session = Depends(get_db),
    _: "User" = Depends(get_current_admin),  # type: ignore[name-defined]
):
    sensor = db.query(Sensor).filter(Sensor.sensor_id == sensor_id).first()
    if not sensor:
        raise HTTPException(status_code=404, detail="Sensor not found")
    db.delete(sensor)
    db.commit()
