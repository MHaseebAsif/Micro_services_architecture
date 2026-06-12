from configs.settings import settings

TORTOISE_ORM = {
    "connections": {"default": settings.database_url},
    "apps": {
        "models": {
            "models": ["models.user_models", "aerich.models"],
            "default_connection": "default",
        }
    },
}
