"""add user student fields

Revision ID: 0001_add_user_student_fields
Revises: 
Create Date: 2025-11-13 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_add_user_student_fields'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add student_id, student_class and bio columns to users table."""
    with op.batch_alter_table('users') as batch_op:
        batch_op.add_column(sa.Column('student_id', sa.Text(), nullable=True))
        batch_op.add_column(sa.Column('student_class', sa.Text(), nullable=True))
        batch_op.add_column(sa.Column('bio', sa.Text(), nullable=True))


def downgrade() -> None:
    """Remove the columns added in upgrade()."""
    with op.batch_alter_table('users') as batch_op:
        batch_op.drop_column('bio')
        batch_op.drop_column('student_class')
        batch_op.drop_column('student_id')
