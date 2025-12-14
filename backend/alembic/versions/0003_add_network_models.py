"""Add intersections, controllers, cameras, sensors, and traffic_data_aggregated (Sprint 2)

Revision ID: 0003_add_network_models
Revises: 0002_add_users_and_audit_logs
Create Date: 2025-06-01 02:00:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = "0003_add_network_models"
down_revision = "0002_add_users_and_audit_logs"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Enums (idempotent creation)
    intersection_status = postgresql.ENUM("Online", "Offline", "Error", name="intersection_status", create_type=False)
    camera_status = postgresql.ENUM("Active", "Inactive", "Faulty", name="camera_status", create_type=False)
    sensor_type = postgresql.ENUM("Loop Detector", "Radar", "Lidar", "Acoustic", name="sensor_type", create_type=False)
    sensor_status = postgresql.ENUM("Active", "Inactive", "Faulty", name="sensor_status", create_type=False)
    congestion_level = postgresql.ENUM("Low", "Moderate", "High", "Severe", name="congestion_level", create_type=False)
    predicted_congestion_level = postgresql.ENUM(
        "Low", "Moderate", "High", "Severe", name="predicted_congestion_level", create_type=False
    )

    # Create enums if they don't exist
    intersection_status.create(op.get_bind(), checkfirst=True)
    camera_status.create(op.get_bind(), checkfirst=True)
    sensor_type.create(op.get_bind(), checkfirst=True)
    sensor_status.create(op.get_bind(), checkfirst=True)
    congestion_level.create(op.get_bind(), checkfirst=True)
    predicted_congestion_level.create(op.get_bind(), checkfirst=True)

    # Tables
    op.create_table(
        "traffic_light_controllers",
        sa.Column("controller_id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("model", sa.String(length=50), nullable=True),
        sa.Column("firmware_version", sa.String(length=20), nullable=True),
        sa.Column("last_maintenance_date", sa.DateTime(), nullable=True),
        sa.Column("installation_date", sa.DateTime(), nullable=True),
        sa.Column("communication_protocol", sa.String(length=50), nullable=True),
    )

    op.create_table(
        "intersections",
        sa.Column("intersection_id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column("traffic_light_controller_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("status", intersection_status, nullable=False, server_default="Online"),
        sa.ForeignKeyConstraint(["traffic_light_controller_id"], ["traffic_light_controllers.controller_id"]),
    )

    op.create_table(
        "cameras",
        sa.Column("camera_id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("intersection_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("location_description", sa.String(length=255), nullable=True),
        sa.Column("ip_address", sa.String(length=64), nullable=True),
        sa.Column("resolution", sa.String(length=20), nullable=True),
        sa.Column("status", camera_status, nullable=False, server_default="Active"),
        sa.Column("stream_url", sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(["intersection_id"], ["intersections.intersection_id"], ondelete="CASCADE"),
    )

    op.create_table(
        "sensors",
        sa.Column("sensor_id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("intersection_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("type", sensor_type, nullable=False),
        sa.Column("status", sensor_status, nullable=False, server_default="Active"),
        sa.Column("installation_date", sa.DateTime(), nullable=True),
        sa.Column("last_calibration", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["intersection_id"], ["intersections.intersection_id"], ondelete="CASCADE"),
    )

    op.create_table(
        "traffic_data_aggregated",
        sa.Column("data_point_id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("timestamp", sa.DateTime(), nullable=False),
        sa.Column("intersection_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("vehicle_count_inbound", sa.Integer(), nullable=True),
        sa.Column("vehicle_count_outbound", sa.Integer(), nullable=True),
        sa.Column("avg_speed_inbound", sa.Float(), nullable=True),
        sa.Column("avg_speed_outbound", sa.Float(), nullable=True),
        sa.Column("congestion_level", congestion_level, nullable=True),
        sa.Column("current_signal_phase", sa.String(length=50), nullable=True),
        sa.Column("predicted_congestion_15min", predicted_congestion_level, nullable=True),
        sa.Column("predicted_delay_min", sa.Float(), nullable=True),
        sa.Column("data_source", sa.String(length=50), nullable=True),
        sa.ForeignKeyConstraint(["intersection_id"], ["intersections.intersection_id"], ondelete="CASCADE"),
    )

    op.create_index(
        "ix_traffic_data_aggregated_intersection_ts",
        "traffic_data_aggregated",
        ["intersection_id", "timestamp"],
    )


def downgrade() -> None:
    op.drop_index("ix_traffic_data_aggregated_intersection_ts", table_name="traffic_data_aggregated")
    op.drop_table("traffic_data_aggregated")
    op.drop_table("sensors")
    op.drop_table("cameras")
    op.drop_table("intersections")
    op.drop_table("traffic_light_controllers")

    # Drop enums
    for enum_name in [
        "predicted_congestion_level",
        "congestion_level",
        "sensor_status",
        "sensor_type",
        "camera_status",
        "intersection_status",
    ]:
        sa.Enum(name=enum_name).drop(op.get_bind(), checkfirst=True)
