"""add class_name column to bookings

Revision ID: 0004_add_bookings_class_name
Revises: 0003_add_notifications_table
Create Date: 2025-11-14 01:10:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0004_add_bookings_class_name'
down_revision = '0003_add_notifications_table'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add class_name to bookings table."""
    with op.batch_alter_table('bookings') as batch_op:
        batch_op.add_column(sa.Column('class_name', sa.String(50), nullable=True))


def downgrade() -> None:
    """Remove the class_name column."""
    with op.batch_alter_table('bookings') as batch_op:
        batch_op.drop_column('class_name')
