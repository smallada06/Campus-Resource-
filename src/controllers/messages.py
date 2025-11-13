"""
Messages controller for the Campus Resource Hub application.

This module handles messaging functionality including inbox, compose,
and message viewing routes.

Author: AiDD 2025
Date: November 7, 2025
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from datetime import datetime
from models.message import Message, MessageType, MessageStatus
from data_access.message_data_access import MessageDataAccess
from data_access.user_data_access import UserDataAccess
from data_access.notification_data_access import NotificationDataAccess
from forms import MessageForm

# Create blueprint
messages_bp = Blueprint('messages', __name__)

# Initialize data access
message_da = MessageDataAccess()
user_da = UserDataAccess()
notif_da = NotificationDataAccess()


@messages_bp.route('/')
@login_required
def inbox():
    """Display user's message inbox."""
    # If login is disabled in testing or user is anonymous, redirect to login
    if not getattr(current_user, 'is_authenticated', False):
        return redirect(url_for('auth.login'))

    # Render the unified messages view (left users list + right chat pane)
    users = user_da.get_active_users()
    # No conversation selected by default
    conversation = []
    # Get per-counterpart unread counts
    unread_map = message_da.get_unread_counts_by_counterpart(current_user.user_id)
    return render_template('messages/view.html',
                           title='Messages',
                           users=users,
                           conversation=conversation,
                           other_user_id=None,
                           unread_map=unread_map)


@messages_bp.route('/send', methods=['POST'])
@login_required
def send_message_api():
    """API endpoint to send a message (supports optimistic UI AJAX calls)."""
    payload = request.get_json() or request.form
    receiver_id = payload.get('receiver_id') or payload.get('recipient_id')
    receiver_email = payload.get('receiver_email')
    subject = payload.get('subject') or payload.get('title') or 'Message'
    content = payload.get('content') or payload.get('message')

    if not getattr(current_user, 'is_authenticated', False):
        return jsonify({'error': 'Unauthorized'}), 401

    if not content:
        return jsonify({'error': 'Empty message'}), 400

    receiver = None
    if receiver_id:
        try:
            receiver = user_da.get_by_id(int(receiver_id))
        except Exception:
            receiver = None

    if not receiver and receiver_email:
        receiver = user_da.find_by_email(receiver_email.strip())

    if not receiver:
        return jsonify({'error': 'Recipient not found'}), 404

    message = message_da.create_message(
        sender_id=current_user.user_id,
        receiver_id=receiver.user_id,
        subject=subject,
        content=content
    )

    if not message:
        return jsonify({'error': 'Failed to send message'}), 500

    return jsonify({'message': message.to_dict(include_relations=True)}), 201


@messages_bp.route('/compose', methods=['GET', 'POST'])
@login_required
def compose():
    """Compose has been disabled; redirect to inbox."""
    flash('Compose has been disabled.', 'info')
    return redirect(url_for('messages.inbox'))


@messages_bp.route('/<int:message_id>')
@login_required
def view(message_id):
    """View a specific message."""
    message = message_da.get_by_id(message_id)
    
    if not message:
        flash('Message not found.', 'error')
        return redirect(url_for('messages.inbox'))
    
    # Check if user is authorized to view this message
    if message.sender_id != current_user.user_id and message.receiver_id != current_user.user_id:
        flash('You are not authorized to view this message.', 'error')
        return redirect(url_for('messages.inbox'))
    
    # If anonymous or login disabled, redirect to login
    if not getattr(current_user, 'is_authenticated', False):
        return redirect(url_for('auth.login'))

    # Mark as read if user is the receiver
    if message.receiver_id == current_user.user_id and message.status == MessageStatus.UNREAD:
        message.mark_as_read()

    # Build conversation between current user and the other participant
    other_user_id = message.sender_id if message.receiver_id == current_user.user_id else message.receiver_id
    conversation = message_da.get_conversation(current_user.user_id, other_user_id)

    return render_template('messages/view.html',
                         title='Conversation',
                         message=message,
                         conversation=conversation,
                         other_user_id=other_user_id,
                         users=user_da.get_active_users())


@messages_bp.route('/<int:message_id>/reply', methods=['GET', 'POST'])
@login_required
def reply(message_id):
    """Reply to a message."""
    original_message = message_da.get_by_id(message_id)
    
    if not original_message:
        flash('Original message not found.', 'error')
        return redirect(url_for('messages.inbox'))
    
    # Check if user is authorized to reply
    if not getattr(current_user, 'is_authenticated', False):
        return redirect(url_for('auth.login'))

    if original_message.receiver_id != current_user.user_id:
        flash('You can only reply to messages sent to you.', 'error')
        return redirect(url_for('messages.inbox'))
    
    form = MessageForm()
    
    if form.validate_on_submit():
        subject = form.subject.data.strip()
        content = form.content.data.strip()
        
        # Create reply message
        reply_message = message_da.create_message(
            sender_id=current_user.user_id,
            receiver_id=original_message.sender_id,
            subject=subject,
            content=content,
            message_type=MessageType.GENERAL,
            reply_to_id=original_message.message_id
        )
        
        if reply_message:
            flash('Reply sent successfully!', 'success')
            return redirect(url_for('messages.view', message_id=original_message.message_id))
        else:
            flash('Failed to send reply. Please try again.', 'error')
    else:
        # Pre-fill form with reply data
        form.receiver_email.data = original_message.sender.email
        form.subject.data = f"Re: {original_message.subject}"
    
    return render_template('messages/compose.html',
                         title='Reply to Message',
                         form=form,
                         original_message=original_message)


@messages_bp.route('/<int:message_id>/delete', methods=['POST'])
@login_required
def delete(message_id):
    """Delete a message."""
    message = message_da.get_by_id(message_id)
    
    if not message:
        flash('Message not found.', 'error')
        return redirect(url_for('messages.inbox'))
    
    # Check if user is authorized to delete this message
    if not getattr(current_user, 'is_authenticated', False):
        return redirect(url_for('auth.login'))

    if message.sender_id != current_user.user_id and message.receiver_id != current_user.user_id:
        flash('You are not authorized to delete this message.', 'error')
        return redirect(url_for('messages.inbox'))
    
    # Mark message as deleted
    message.delete()
    flash('Message deleted successfully.', 'success')
    
    return redirect(url_for('messages.inbox'))


@messages_bp.route('/unread-count')
@login_required
def unread_count():
    """Get count of unread messages for current user (AJAX endpoint)."""
    # If anonymous, return zero counts (useful for pages rendered without login enforcement)
    if not getattr(current_user, 'is_authenticated', False):
        return jsonify({'unread': 0, 'notifications': 0})

    count = message_da.get_unread_count(current_user.user_id)
    # Also include unified notification count
    try:
        ncount = notif_da.unread_count(current_user.user_id)
    except Exception:
        ncount = 0
    # Return structured payload expected by frontend badge updater
    return jsonify({'unread': count, 'notifications': ncount})


@messages_bp.route('/with/<int:other_user_id>')
@login_required
def view_with_user(other_user_id):
    """View conversation with a specific user id."""
    # Ensure other user exists
    other = user_da.get_by_id(other_user_id)
    if not other:
        flash('User not found.', 'error')
        return redirect(url_for('messages.inbox'))

    # Build conversation between current user and the other participant
    conversation = message_da.get_conversation(current_user.user_id, other_user_id)

    # Mark unread messages as read for this conversation where current_user is receiver
    for msg in conversation:
        if msg.receiver_id == current_user.user_id and msg.status.name == 'UNREAD':
            try:
                msg.mark_as_read()
            except Exception:
                pass

    unread_map = message_da.get_unread_counts_by_counterpart(current_user.user_id)
    return render_template('messages/view.html',
                         title='Conversation',
                         message=None,
                         conversation=conversation,
                         other_user_id=other_user_id,
                         users=user_da.get_active_users(),
                         unread_map=unread_map)
