from datetime import datetime
from typing import List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models_alerts import Alert
from app.db.models_network import TrafficDataAggregated
from app.schemas_alerts import AlertCreate


class AlertService:
    """Service for generating and managing traffic alerts."""

    # Alert generation rules and thresholds
    CONGESTION_THRESHOLDS = {
        "High_Congestion": {"threshold": 200, "severity": "High"},
        "Severe_Congestion": {"threshold": 300, "severity": "Critical"},
    }

    SPEED_THRESHOLDS = {
        "Low_Speed": {"threshold": 15.0, "severity": "Medium"},
        "Critical_Speed": {"threshold": 10.0, "severity": "High"},
    }

    DELAY_THRESHOLDS = {
        "High_Delay": {"threshold": 10.0, "severity": "Medium"},
        "Critical_Delay": {"threshold": 20.0, "severity": "Critical"},
    }

    @classmethod
    def generate_alerts_for_traffic_data(
        cls, traffic_data: TrafficDataAggregated, db: Session
    ) -> List[Alert]:
        """Generate alerts based on traffic data analysis."""
        alerts = []

        # Check for congestion alerts
        total_vehicles = (traffic_data.vehicle_count_inbound or 0) + (
            traffic_data.vehicle_count_outbound or 0
        )
        congestion_alerts = cls._check_congestion_alerts(traffic_data, total_vehicles)
        alerts.extend(congestion_alerts)

        # Check for speed alerts
        speed_alerts = cls._check_speed_alerts(traffic_data)
        alerts.extend(speed_alerts)

        # Check for delay alerts
        delay_alerts = cls._check_delay_alerts(traffic_data)
        alerts.extend(delay_alerts)

        # Create alert records in database
        created_alerts = []
        for alert_data in alerts:
            # Check if similar alert already exists and is active
            existing_alert = (
                db.query(Alert)
                .filter(
                    Alert.intersection_id == traffic_data.intersection_id,
                    Alert.alert_type == alert_data["alert_type"],
                    Alert.status == "Active",
                )
                .first()
            )

            if not existing_alert:
                alert = Alert(**alert_data)
                db.add(alert)
                created_alerts.append(alert)

        if created_alerts:
            db.commit()
            for alert in created_alerts:
                db.refresh(alert)

        return created_alerts

    @classmethod
    def _check_congestion_alerts(
        cls, traffic_data: TrafficDataAggregated, total_vehicles: int
    ) -> List[dict]:
        """Check for congestion-based alerts."""
        alerts = []

        for alert_type, config in cls.CONGESTION_THRESHOLDS.items():
            if total_vehicles >= config["threshold"]:
                alerts.append({
                    "intersection_id": traffic_data.intersection_id,
                    "alert_type": alert_type,
                    "severity": config["severity"],
                    "title": f"{alert_type.replace('_', ' ')} Detected",
                    "description": f"Total vehicle count ({total_vehicles}) exceeds threshold ({config['threshold']})",
                    "threshold_value": float(config["threshold"]),
                    "actual_value": float(total_vehicles),
                    "status": "Active",
                    "created_at": datetime.utcnow(),
                })

        return alerts

    @classmethod
    def _check_speed_alerts(cls, traffic_data: TrafficDataAggregated) -> List[dict]:
        """Check for speed-based alerts."""
        alerts = []

        # Check average speed across both directions
        speeds = [
            traffic_data.avg_speed_inbound,
            traffic_data.avg_speed_outbound,
        ]
        avg_speed = sum(s for s in speeds if s is not None) / len([s for s in speeds if s is not None])

        if avg_speed is not None:
            for alert_type, config in cls.SPEED_THRESHOLDS.items():
                if avg_speed <= config["threshold"]:
                    alerts.append({
                        "intersection_id": traffic_data.intersection_id,
                        "alert_type": alert_type,
                        "severity": config["severity"],
                        "title": f"{alert_type.replace('_', ' ')} Detected",
                        "description": f"Average speed ({avg_speed:.1f} km/h) is below threshold ({config['threshold']} km/h)",
                        "threshold_value": float(config["threshold"]),
                        "actual_value": float(avg_speed),
                        "status": "Active",
                        "created_at": datetime.utcnow(),
                    })

        return alerts

    @classmethod
    def _check_delay_alerts(cls, traffic_data: TrafficDataAggregated) -> List[dict]:
        """Check for delay-based alerts."""
        alerts = []

        if traffic_data.predicted_delay_min is not None:
            for alert_type, config in cls.DELAY_THRESHOLDS.items():
                if traffic_data.predicted_delay_min >= config["threshold"]:
                    alerts.append({
                        "intersection_id": traffic_data.intersection_id,
                        "alert_type": alert_type,
                        "severity": config["severity"],
                        "title": f"{alert_type.replace('_', ' ')} Predicted",
                        "description": f"Predicted delay ({traffic_data.predicted_delay_min:.1f} min) exceeds threshold ({config['threshold']} min)",
                        "threshold_value": float(config["threshold"]),
                        "actual_value": float(traffic_data.predicted_delay_min),
                        "status": "Active",
                        "created_at": datetime.utcnow(),
                    })

        return alerts

    @classmethod
    def acknowledge_alert(cls, alert_id: UUID, user_id: UUID, db: Session) -> Optional[Alert]:
        """Acknowledge an alert."""
        alert = db.query(Alert).filter(Alert.alert_id == alert_id).first()
        if alert and alert.status == "Active":
            alert.status = "Acknowledged"
            alert.acknowledged_by = user_id
            alert.acknowledged_at = datetime.utcnow()
            db.commit()
            db.refresh(alert)
            return alert
        return None

    @classmethod
    def resolve_alert(cls, alert_id: UUID, user_id: UUID, db: Session) -> Optional[Alert]:
        """Resolve an alert."""
        alert = db.query(Alert).filter(Alert.alert_id == alert_id).first()
        if alert and alert.status in ["Active", "Acknowledged"]:
            alert.status = "Resolved"
            alert.resolved_by = user_id
            alert.resolved_at = datetime.utcnow()
            db.commit()
            db.refresh(alert)
            return alert
        return None
