from configs.settings import settings


def get_tortoise_config() -> dict:
    """Build Tortoise ORM config consumed by FastAPI and Aerich."""
    return {
        "connections": {
            "default": {
                "engine": "tortoise.backends.asyncpg",
                "credentials": _parse_credentials(settings.database_url),
                "minsize": settings.db_min_connections,
                "maxsize": settings.db_max_connections,
            }
        },
        "apps": {
            "models": {
                "models": settings.tortoise_model_modules,
                "default_connection": "default",
            }
        },
        "timezone": settings.db_timezone,
    }


def _parse_credentials(database_url: str) -> dict:
    """Parse postgres:// URL into asyncpg credential dict for Tortoise."""
    # Tortoise also accepts a plain connection string; credentials dict enables pool tuning.
    from urllib.parse import urlparse

    parsed = urlparse(database_url)
    return {
        "host": parsed.hostname or "localhost",
        "port": parsed.port or 5432,
        "user": parsed.username or "postgres",
        "password": parsed.password or "",
        "database": (parsed.path or "/auth_db").lstrip("/"),
    }


# Aerich reads this symbol from aerich.ini: tortoise_orm = configs.database.TORTOISE_ORM
TORTOISE_ORM = get_tortoise_config()
