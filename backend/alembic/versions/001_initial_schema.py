"""Initial schema

Revision ID: 001
Revises: 
Create Date: 2025-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create vehicles table
    op.create_table(
        'vehicles',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('vehicle_number', sa.String(length=20), nullable=False),
        sa.Column('make', sa.String(length=50), nullable=True),
        sa.Column('model', sa.String(length=100), nullable=True),
        sa.Column('year', sa.Integer(), nullable=True),
        sa.Column('fuel_type', sa.String(length=20), nullable=True),
        sa.Column('color', sa.String(length=30), nullable=True),
        sa.Column('rto_data', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('owner_count', sa.Integer(), nullable=True),
        sa.Column('insurance_expiry', sa.Date(), nullable=True),
        sa.Column('hypothecation', sa.Boolean(), nullable=True, server_default='false'),
        sa.Column('challan_count', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('fitness_upto', sa.Date(), nullable=True),
        sa.Column('blacklist_status', sa.Boolean(), nullable=True, server_default='false'),
        sa.Column('last_fetched_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('vehicle_number')
    )
    op.create_index(op.f('ix_vehicles_vehicle_number'), 'vehicles', ['vehicle_number'], unique=False)

    # Create reports table
    op.create_table(
        'reports',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('vehicle_number', sa.String(length=20), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=True, server_default='processing'),
        sa.Column('trust_score', sa.String(length=2), nullable=True),
        sa.Column('trust_score_numeric', sa.Integer(), nullable=True),
        sa.Column('rto_data', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('damage_data', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('price_data', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('maintenance_data', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('negotiation_script', sa.Text(), nullable=True),
        sa.Column('photo_urls', postgresql.ARRAY(sa.Text()), nullable=True),
        sa.Column('annotated_photo_urls', postgresql.ARRAY(sa.Text()), nullable=True),
        sa.Column('processing_started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('processing_completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('share_token', sa.String(length=64), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('share_token')
    )
    op.create_index(op.f('ix_reports_vehicle_number'), 'reports', ['vehicle_number'], unique=False)
    op.create_index(op.f('ix_reports_share_token'), 'reports', ['share_token'], unique=False)

    # Create listings_cache table
    op.create_table(
        'listings_cache',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('make', sa.String(length=50), nullable=True),
        sa.Column('model', sa.String(length=100), nullable=True),
        sa.Column('year', sa.Integer(), nullable=True),
        sa.Column('mileage', sa.Integer(), nullable=True),
        sa.Column('fuel_type', sa.String(length=20), nullable=True),
        sa.Column('transmission', sa.String(length=20), nullable=True),
        sa.Column('city', sa.String(length=50), nullable=True),
        sa.Column('asking_price', sa.Integer(), nullable=True),
        sa.Column('seller_type', sa.String(length=20), nullable=True),
        sa.Column('platform', sa.String(length=20), nullable=True),
        sa.Column('listing_url', sa.Text(), nullable=True),
        sa.Column('scraped_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_listings_cache_make'), 'listings_cache', ['make'], unique=False)
    op.create_index(op.f('ix_listings_cache_model'), 'listings_cache', ['model'], unique=False)
    op.create_index(op.f('ix_listings_cache_year'), 'listings_cache', ['year'], unique=False)
    op.create_index(op.f('ix_listings_cache_fuel_type'), 'listings_cache', ['fuel_type'], unique=False)
    op.create_index(op.f('ix_listings_cache_city'), 'listings_cache', ['city'], unique=False)
    op.create_index(op.f('ix_listings_cache_asking_price'), 'listings_cache', ['asking_price'], unique=False)

    # Create known_faults table
    op.create_table(
        'known_faults',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('make', sa.String(length=50), nullable=True),
        sa.Column('model', sa.String(length=100), nullable=True),
        sa.Column('year_from', sa.Integer(), nullable=True),
        sa.Column('year_to', sa.Integer(), nullable=True),
        sa.Column('fault_description', sa.Text(), nullable=True),
        sa.Column('avg_fix_cost_inr', sa.Integer(), nullable=True),
        sa.Column('severity', sa.String(length=10), nullable=True),
        sa.Column('source_url', sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_known_faults_make'), 'known_faults', ['make'], unique=False)
    op.create_index(op.f('ix_known_faults_model'), 'known_faults', ['model'], unique=False)
    op.create_index(op.f('ix_known_faults_year_from'), 'known_faults', ['year_from'], unique=False)
    op.create_index(op.f('ix_known_faults_year_to'), 'known_faults', ['year_to'], unique=False)


def downgrade() -> None:
    op.drop_table('known_faults')
    op.drop_table('listings_cache')
    op.drop_table('reports')
    op.drop_table('vehicles')
