from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.v1.routes.auth import get_current_admin, get_current_user
from app.db.models_network import Intersection, TrafficLightController
from app.db.session import get_db
from app.schemas_network import (
    IntersectionCreate,
    IntersectionRead,
    TrafficLightControllerCreate,
    TrafficLightControllerRead,
)

router = APIRouter()


@router.post("/controllers", response_model=TrafficLightControllerRead, status_code=status.HTTP_201_CREATED)
def create_controller(
    controller_in: TrafficLightControllerCreate,
    db: Session = Depends(get_db),
    _: "User" = Depends(get_current_admin),  # type: ignore[name-defined]
):
    controller = TrafficLightController(**controller_in.model_dump())
    db.add(controller)
    db.commit()
    db.refresh(controller)
    return controller


@router.get("/controllers", response_model=List[TrafficLightControllerRead])
def list_controllers(
    db: Session = Depends(get_db),
    _: "User" = Depends(get_current_user),  # type: ignore[name-defined]
):
    return db.query(TrafficLightController).all()


@router.post("/", response_model=IntersectionRead, status_code=status.HTTP_201_CREATED)
def create_intersection(
    intersection_in: IntersectionCreate,
    db: Session = Depends(get_db),
    _: "User" = Depends(get_current_admin),  # type: ignore[name-defined]
):
    intersection = Intersection(
        name=intersection_in.name,
        latitude=intersection_in.latitude,
        longitude=intersection_in.longitude,
        traffic_light_controller_id=intersection_in.traffic_light_controller_id,
    )
    db.add(intersection)
    db.commit()
    db.refresh(intersection)
    return intersection


@router.get("/", response_model=List[IntersectionRead])
def list_intersections(
    db: Session = Depends(get_db),
    _: "User" = Depends(get_current_user),  # type: ignore[name-defined]
):
    return db.query(Intersection).all()


@router.get("/{intersection_id}", response_model=IntersectionRead)
def get_intersection(
    intersection_id: UUID,
    db: Session = Depends(get_db),
    _: "User" = Depends(get_current_user),  # type: ignore[name-defined]
):
    intersection = db.query(Intersection).filter(Intersection.intersection_id == intersection_id).first()
    if not intersection:
        raise HTTPException(status_code=404, detail="Intersection not found")
    return intersection
