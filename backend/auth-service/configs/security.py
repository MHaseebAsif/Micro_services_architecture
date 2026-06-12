from pathlib import Path

from configs.settings import settings


def load_private_key() -> str:
    if settings.jwt_private_key:
        return settings.jwt_private_key
    path = Path(settings.jwt_private_key_path)
    if path.exists():
        return path.read_text()
    raise FileNotFoundError(f"JWT private key not found at {path}")


def load_public_key() -> str:
    if settings.jwt_public_key:
        return settings.jwt_public_key
    path = Path(settings.jwt_public_key_path)
    if path.exists():
        return path.read_text()
    raise FileNotFoundError(f"JWT public key not found at {path}")
