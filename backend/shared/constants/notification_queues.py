"""RabbitMQ queue bindings for notification-service."""

NOTIFICATION_SERVICE = "notification-service"

NOTIFICATION_EVENTS = [
    # Email — OTP
    "auth.otp_sent",
    "auth.email_verification_sent",
    # Email — welcome
    "user.created",
    "user.verified",
    "auth.user_verified",
    # Email — password reset
    "forgot.password",
    "auth.password_reset_requested",
    # In-app (existing)
    "document.index_completed",
    "document.index_failed",
    "user.role_changed",
]
