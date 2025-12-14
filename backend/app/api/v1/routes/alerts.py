from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from app.api.v1.routes.auth import get_current_admin, get_current_user
from app.db.models_alerts import Alert
from app.db.models_user import User
from app.db.session import get_db
from app.schemas_alerts import AlertRead, AlertSummary, AlertUpdate
from app.services.alert_service import AlertService

router = APIRouter()


@router.get("/", response_model=List[AlertRead])
def get_alerts(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = Query(None, description="Filter by status: Active, Acknowledged, Resolved"),
    severity: Optional[str] = Query(None, description="Filter by severity: Low, Medium, High, Critical"),
    intersection_id: Optional[UUID] = Query(None, description="Filter by intersection ID"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get alerts with optional filtering."""
    query = db.query(Alert)
    
    if status:
        query = query.filter(Alert.status == status)
    if severity:
        query = query.filter(Alert.severity == severity)
    if intersection_id:
        query = query.filter(Alert.intersection_id == intersection_id)
    
    alerts = (
        query.order_by(desc(Alert.created_at))
        .offset(skip)
        .limit(limit)
        .all()
    )
    
    return alerts


@router.get("/summary", response_model=AlertSummary)
def get_alert_summary(
    intersection_id: Optional[UUID] = Query(None, description="Filter by intersection ID"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get alert summary statistics."""
    query = db.query(Alert)
    
    if intersection_id:
        query = query.filter(Alert.intersection_id == intersection_id)
    
    # Get total counts
    total_alerts = query.count()
    active_alerts = query.filter(Alert.status == "Active").count()
    
    # Get severity counts for active alerts
    severity_counts = (
        query.filter(Alert.status == "Active")
        .with_entities(Alert.severity, func.count(Alert.alert_id))
        .group_by(Alert.severity)
        .all()
    )
    
    severity_dict = {severity: count for severity, count in severity_counts}
    
    return AlertSummary(
        total_alerts=total_alerts,
        active_alerts=active_alerts,
        critical_alerts=severity_dict.get("Critical", 0),
        high_alerts=severity_dict.get("High", 0),
        medium_alerts=severity_dict.get("Medium", 0),
        low_alerts=severity_dict.get("Low", 0),
    )


@router.get("/{alert_id}", response_model=AlertRead)
def get_alert(
    alert_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get a specific alert by ID."""
    alert = db.query(Alert).filter(Alert.alert_id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert


@router.patch("/{alert_id}/acknowledge", response_model=AlertRead)
def acknowledge_alert(
    alert_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Acknowledge an alert."""
    alert = AlertService.acknowledge_alert(alert_id, current_user.user_id, db)
    if not alert:
        raise HTTPException(
            status_code=404, 
            detail="Alert not found or already acknowledged/resolved"
        )
    return alert


@router.patch("/{alert_id}/resolve", response_model=AlertRead)
def resolve_alert(
    alert_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Resolve an alert."""
    alert = AlertService.resolve_alert(alert_id, current_user.user_id, db)
    if not alert:
        raise HTTPException(
            status_code=404, 
            detail="Alert not found or already resolved"
        )
    return alert


@router.delete("/{alert_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_alert(
    alert_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Delete an alert (Admin only)."""
    alert = db.query(Alert).filter(Alert.alert_id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    db.delete(alert)
    db.commit()


@router.get("/intersection/{intersection_id}", response_model=List[AlertRead])
def get_intersection_alerts(
    intersection_id: UUID,
    status: Optional[str] = Query(None, description="Filter by status"),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get alerts for a specific intersection."""
    query = db.query(Alert).filter(Alert.intersection_id == intersection_id)
    
    if status:
        query = query.filter(Alert.status == status)
    
    alerts = (
        query.order_by(desc(Alert.created_at))
        .limit(limit)
        .all()
    )
    
    return alerts
