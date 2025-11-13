"""Simple email logger to simulate sending emails with attachments.

Appends send attempts to `instance/email_outbox.log` for development.
"""
import os
from datetime import datetime


def _outbox_path(app_root=None):
    base = app_root or os.getcwd()
    os.makedirs(os.path.join(base, 'instance'), exist_ok=True)
    return os.path.join(base, 'instance', 'email_outbox.log')


def log_email(to_address, subject, body, attachments=None, app_root=None):
    path = _outbox_path(app_root)
    with open(path, 'a', encoding='utf-8') as f:
        f.write(f"TO: {to_address}\n")
        f.write(f"SUBJECT: {subject}\n")
        f.write(f"BODY: {body}\n")
        if attachments:
            for a in attachments:
                f.write(f"ATTACHMENT: {a}\n")
        f.write('---\n')
