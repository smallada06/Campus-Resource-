"""Email service shim for development.

Provides a small helper to simulate sending emails by writing to the
development outbox via `utils.email_logger.log_email`.
"""
from typing import Optional
try:
	from utils.email_logger import log_email
except Exception:
	log_email = None


def send_email_notification(to_address: str, subject: str, body: str, attachments: Optional[list] = None):
	"""Send (simulate) an email notification by delegating to the email logger.

	This function is intentionally lightweight for development/testing.
	"""
	try:
		if log_email:
			log_email(to_address, subject, body, attachments)
		else:
			# Fallback: write a simple file in instance/outbox
			import os
			out = os.path.join(os.getcwd(), 'instance', 'email_outbox.log')
			os.makedirs(os.path.dirname(out), exist_ok=True)
			with open(out, 'a', encoding='utf-8') as f:
				f.write(f"TO: {to_address}\nSUBJECT: {subject}\nBODY: {body}\n---\n")
		return True
	except Exception:
		return False
