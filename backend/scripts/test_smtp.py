#!/usr/bin/env python3
"""Send a test OTP email through notification-service SMTP settings."""

from __future__ import annotations

import asyncio
import os
import sys

# Allow running from repo root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "notification-service"))

from helpers.email_helper import EmailHelper  # noqa: E402
from configs.settings import settings  # noqa: E402


async def main() -> int:
    to_email = sys.argv[1] if len(sys.argv) > 1 else settings.smtp_username
    if not to_email:
        print("Usage: python test_smtp.py you@email.com")
        print("Or set SMTP_USERNAME in backend/docker/.env")
        return 1

    print(f"SMTP provider : {settings.smtp_provider}")
    print(f"SMTP host     : {settings.smtp_host}:{settings.smtp_port}")
    print(f"SMTP user     : {settings.smtp_username or '(none)'}")
    print(f"From address  : {settings.resolved_email_from}")
    print(f"Sending test OTP to: {to_email}")

    helper = EmailHelper()
    await helper.send(
        to_email,
        "Knowledge Base — SMTP test",
        "Your verification code is: 123456\n\nIf you received this, SMTP is working.",
    )
    print("SUCCESS — check your inbox (and spam folder).")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(asyncio.run(main()))
    except Exception as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
