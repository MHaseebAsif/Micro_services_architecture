import hashlib
import secrets


class ResetTokenHelper:
    """Cryptographically secure password-reset token utilities."""

    @staticmethod
    def generate_token(byte_length: int = 32) -> str:
        return secrets.token_urlsafe(byte_length)

    @staticmethod
    def hash_token(token: str) -> str:
        return hashlib.sha256(token.encode()).hexdigest()

    @staticmethod
    def constant_time_compare(plain: str, hashed: str) -> bool:
        import hmac

        return hmac.compare_digest(ResetTokenHelper.hash_token(plain), hashed)
