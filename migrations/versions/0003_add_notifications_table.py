"""create notifications table

Revision ID: 0003_add_notifications_table
Revises: 0002_add_availability_hours
Create Date: 2025-11-14 00:50:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0003_add_notifications_table'
down_revision = '0002_add_availability_hours'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create notifications table."""
    op.create_table(
        'notifications',
        sa.Column('notification_id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('user_id', sa.Integer, sa.ForeignKey('users.user_id'), nullable=False, index=True),
        sa.Column('notif_type', sa.String(50), nullable=False),
        sa.Column('related_booking_id', sa.Integer, sa.ForeignKey('bookings.booking_id'), nullable=True, index=True),
        sa.Column('related_resource_id', sa.Integer, sa.ForeignKey('resources.resource_id'), nullable=True, index=True),
        sa.Column('payload', sa.Text, nullable=True),
        sa.Column('is_read', sa.Boolean, nullable=False, server_default=sa.text('0')),
        sa.Column('read_at', sa.DateTime, nullable=True),
        sa.Column('created_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
    )


def downgrade() -> None:
    """Drop notifications table."""
    op.drop_table('notifications')
