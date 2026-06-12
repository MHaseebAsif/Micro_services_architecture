from configs.settings import settings

TORTOISE_ORM = {
    "connections": {"default": settings.database_url},
    "apps": {
        "models": {
            "models": ["models.notification_models", "aerich.models"],
            "default_connection": "default",
        }
    },
}
