"""Default email template bodies (used when DB templates are absent)."""

OTP_EMAIL_SUBJECT = "Your verification code"
OTP_EMAIL_BODY = """Hello {full_name},

Your verification code is: {otp_code}

This code expires in {expires_minutes} minutes.
If you did not request this, please ignore this email.

— Knowledge Base Team"""

WELCOME_EMAIL_SUBJECT = "Welcome to Knowledge Base"
WELCOME_EMAIL_BODY = """Hello {full_name},

Welcome to Knowledge Base! Your email has been verified and your account is ready.

Get started by logging in at: {app_url}/api/auth/login

— Knowledge Base Team"""

PASSWORD_RESET_SUBJECT = "Reset your password"
PASSWORD_RESET_BODY = """Hello,

We received a request to reset your password for {email}.

Use this link to reset your password:
{reset_url}

Or enter this token manually: {reset_token}

This link expires at {expires_at}.
If you did not request a reset, ignore this email.

— Knowledge Base Team"""
