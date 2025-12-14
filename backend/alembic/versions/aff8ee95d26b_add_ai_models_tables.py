"""add_ai_models_tables

Revision ID: aff8ee95d26b
Revises: 8ce66b24b2a4
Create Date: 2025-12-09 14:39:17.840404
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'aff8ee95d26b'
down_revision = '8ce66b24b2a4'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create ai_models table
    op.create_table(
        'ai_models',
        sa.Column('model_id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('model_type', sa.String(length=50), nullable=False),
        sa.Column('version', sa.String(length=20), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('file_path', sa.String(length=500), nullable=True),
        sa.Column('config', sa.JSON(), nullable=True),
        sa.Column('performance_metrics', sa.JSON(), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('trained_at', sa.DateTime(), nullable=True),
        sa.Column('last_used_at', sa.DateTime(), nullable=True),
        sa.Column('created_by', sa.UUID(), nullable=True),
        sa.PrimaryKeyConstraint('model_id')
    )

    # Create model_predictions table
    op.create_table(
        'model_predictions',
        sa.Column('prediction_id', sa.UUID(), nullable=False),
        sa.Column('model_id', sa.UUID(), nullable=False),
        sa.Column('intersection_id', sa.UUID(), nullable=False),
        sa.Column('prediction_type', sa.String(length=50), nullable=False),
        sa.Column('input_data', sa.JSON(), nullable=False),
        sa.Column('prediction_value', sa.Float(), nullable=True),
        sa.Column('prediction_category', sa.String(length=50), nullable=True),
        sa.Column('confidence_score', sa.Float(), nullable=True),
        sa.Column('prediction_horizon_minutes', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('actual_value', sa.Float(), nullable=True),
        sa.Column('accuracy_score', sa.Float(), nullable=True),
        sa.PrimaryKeyConstraint('prediction_id')
    )

    # Create rl_actions table
    op.create_table(
        'rl_actions',
        sa.Column('action_id', sa.UUID(), nullable=False),
        sa.Column('model_id', sa.UUID(), nullable=False),
        sa.Column('intersection_id', sa.UUID(), nullable=False),
        sa.Column('state_data', sa.JSON(), nullable=False),
        sa.Column('recommended_action', sa.String(length=100), nullable=False),
        sa.Column('action_value', sa.Float(), nullable=True),
        sa.Column('confidence_score', sa.Float(), nullable=True),
        sa.Column('applied', sa.String(length=20), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('applied_at', sa.DateTime(), nullable=True),
        sa.Column('reward', sa.Float(), nullable=True),
        sa.Column('next_state_data', sa.JSON(), nullable=True),
        sa.PrimaryKeyConstraint('action_id')
    )


def downgrade() -> None:
    op.drop_table('rl_actions')
    op.drop_table('model_predictions')
    op.drop_table('ai_models')
