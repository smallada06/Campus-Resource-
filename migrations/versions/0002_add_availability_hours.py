"""add availability_hours to resources

Revision ID: 0002_add_availability_hours
Revises: 0001_add_user_student_fields
Create Date: 2025-11-13 00:30:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0002_add_availability_hours'
down_revision = '0001_add_user_student_fields'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add availability_hours column to resources table."""
    with op.batch_alter_table('resources') as batch_op:
        batch_op.add_column(sa.Column('availability_hours', sa.Text(), nullable=True))


def downgrade() -> None:
    """Remove availability_hours column from resources table."""
    with op.batch_alter_table('resources') as batch_op:
        batch_op.drop_column('availability_hours')
