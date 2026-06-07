"""initial schema

Revision ID: 001_initial
Revises: 
Create Date: 2026-01-01 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # users
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('email', sa.String(255), nullable=False, unique=True),
        sa.Column('hashed_password', sa.Text(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, default=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('last_login_at', sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index('ix_users_email', 'users', ['email'])

    # user_profiles
    op.create_table(
        'user_profiles',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, unique=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('city', sa.String(50), nullable=False),
        sa.Column('home_area', sa.String(100), nullable=True),
        sa.Column('work_area', sa.String(100), nullable=True),
        sa.Column('commute_distance_km', sa.Numeric(6, 2), nullable=True),
        sa.Column('primary_transport', sa.String(30), nullable=False),
        sa.Column('diet_type', sa.String(20), nullable=False),
        sa.Column('electricity_range', sa.String(20), nullable=True),
        sa.Column('household_size', sa.SmallInteger(), nullable=True),
        sa.Column('baseline_monthly_co2_kg', sa.Numeric(8, 2), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
    )

    # budget_limits
    op.create_table(
        'budget_limits',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('month_year', sa.Date(), nullable=False),
        sa.Column('overall_limit', sa.Numeric(10, 2), nullable=True),
        sa.Column('transport_limit', sa.Numeric(10, 2), nullable=True),
        sa.Column('food_limit', sa.Numeric(10, 2), nullable=True),
        sa.Column('energy_limit', sa.Numeric(10, 2), nullable=True),
        sa.Column('shopping_limit', sa.Numeric(10, 2), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index('ix_budget_limits_user_id', 'budget_limits', ['user_id'])

    # daily_logs
    op.create_table(
        'daily_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('log_date', sa.Date(), nullable=False),
        sa.Column('raw_chat_text', sa.Text(), nullable=True),
        sa.Column('ai_response_text', sa.Text(), nullable=True),
        sa.Column('ai_tip', sa.Text(), nullable=True),
        sa.Column('total_spend_inr', sa.Numeric(10, 2), nullable=False, default=0),
        sa.Column('total_co2_kg', sa.Numeric(8, 3), nullable=False, default=0),
        sa.Column('potential_saving_inr', sa.Numeric(10, 2), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('user_id', 'log_date', name='uq_user_log_date'),
    )
    op.create_index('ix_daily_logs_user_id', 'daily_logs', ['user_id'])
    op.create_index('ix_daily_logs_log_date', 'daily_logs', ['log_date'])

    # log_entries
    op.create_table(
        'log_entries',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('log_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('daily_logs.id', ondelete='CASCADE'), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('category', sa.String(20), nullable=False),
        sa.Column('activity_label', sa.String(200), nullable=True),
        sa.Column('quantity', sa.Numeric(10, 3), nullable=True),
        sa.Column('quantity_unit', sa.String(20), nullable=True),
        sa.Column('spend_inr', sa.Numeric(10, 2), nullable=False, default=0),
        sa.Column('co2_kg', sa.Numeric(8, 3), nullable=False, default=0),
        sa.Column('emission_factor_used', sa.Numeric(8, 4), nullable=True),
    )
    op.create_index('ix_log_entries_log_id', 'log_entries', ['log_id'])
    op.create_index('ix_log_entries_user_id', 'log_entries', ['user_id'])

    # monthly_summaries
    op.create_table(
        'monthly_summaries',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('month_year', sa.Date(), nullable=False),
        sa.Column('days_logged', sa.SmallInteger(), nullable=False, default=0),
        sa.Column('total_spend_inr', sa.Numeric(10, 2), nullable=False, default=0),
        sa.Column('total_co2_kg', sa.Numeric(8, 2), nullable=False, default=0),
        sa.Column('baseline_co2_kg', sa.Numeric(8, 2), nullable=False, default=0),
        sa.Column('co2_saved_vs_baseline', sa.Numeric(8, 2), nullable=False, default=0),
        sa.Column('transport_co2_kg', sa.Numeric(8, 2), nullable=False, default=0),
        sa.Column('food_co2_kg', sa.Numeric(8, 2), nullable=False, default=0),
        sa.Column('energy_co2_kg', sa.Numeric(8, 2), nullable=False, default=0),
        sa.Column('shopping_co2_kg', sa.Numeric(8, 2), nullable=False, default=0),
        sa.Column('transport_spend_inr', sa.Numeric(10, 2), nullable=False, default=0),
        sa.Column('food_spend_inr', sa.Numeric(10, 2), nullable=False, default=0),
        sa.Column('energy_spend_inr', sa.Numeric(10, 2), nullable=False, default=0),
        sa.Column('shopping_spend_inr', sa.Numeric(10, 2), nullable=False, default=0),
        sa.Column('top_emission_category', sa.String(20), nullable=True),
        sa.Column('ai_monthly_insight', sa.Text(), nullable=True),
        sa.Column('generated_at', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('user_id', 'month_year', name='uq_user_month'),
    )
    op.create_index('ix_monthly_summaries_user_id', 'monthly_summaries', ['user_id'])

    # notifications
    op.create_table(
        'notifications',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('type', sa.String(30), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('is_read', sa.Boolean(), nullable=False, default=False),
        sa.Column('related_category', sa.String(20), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index('ix_notifications_user_id', 'notifications', ['user_id'])
    op.create_index('ix_notifications_created_at', 'notifications', ['created_at'])


def downgrade() -> None:
    op.drop_table('notifications')
    op.drop_table('monthly_summaries')
    op.drop_table('log_entries')
    op.drop_table('daily_logs')
    op.drop_table('budget_limits')
    op.drop_table('user_profiles')
    op.drop_table('users')
