"""RabbitMQ queue bindings for auth-service."""

AUTH_SERVICE = "auth-service"

AUTH_QUEUES = [
    "user.created",
    "user.verified",
    "forgot.password",
    "password.changed",
]
