"""add_alerts_table

Revision ID: 8ce66b24b2a4
Revises: 0003_add_network_models
Create Date: 2025-12-09 14:14:49.676324
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '8ce66b24b2a4'
down_revision = '0003_add_network_models'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create alerts table
    op.create_table(
        'alerts',
        sa.Column('alert_id', sa.UUID(), nullable=False),
        sa.Column('intersection_id', sa.UUID(), nullable=False),
        sa.Column('alert_type', sa.String(length=50), nullable=False),
        sa.Column('severity', sa.String(length=20), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('threshold_value', sa.Float(), nullable=True),
        sa.Column('actual_value', sa.Float(), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('acknowledged_at', sa.DateTime(), nullable=True),
        sa.Column('resolved_at', sa.DateTime(), nullable=True),
        sa.Column('acknowledged_by', sa.UUID(), nullable=True),
        sa.Column('resolved_by', sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(['acknowledged_by'], ['users.user_id'], ),
        sa.ForeignKeyConstraint(['intersection_id'], ['intersections.intersection_id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['resolved_by'], ['users.user_id'], ),
        sa.PrimaryKeyConstraint('alert_id')
    )


def downgrade() -> None:
    op.drop_table('alerts')
