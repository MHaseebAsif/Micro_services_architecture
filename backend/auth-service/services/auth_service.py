from services.token_service import TokenService


class AuthService:
    """Thin facade for logout and shared auth operations."""

    def __init__(self) -> None:
        self.token_service = TokenService()

    async def logout(self, access_token: str, refresh_token: str | None = None) -> None:
        await self.token_service.revoke_access_token(access_token)
        if refresh_token:
            await self.token_service.revoke_refresh_token(refresh_token)
