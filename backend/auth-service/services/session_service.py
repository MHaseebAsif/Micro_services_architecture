from configs.settings import settings
from helpers.rate_limit_helper import RateLimitHelper
from shared.constants.redis_keys import login_rate_limit


class SessionService:
    def __init__(self) -> None:
        self.rate_limiter = RateLimitHelper()

    async def check_login_rate_limit(self, identifier: str) -> bool:
        return await self.rate_limiter.is_allowed(
            login_rate_limit(identifier),
            settings.login_rate_limit,
            settings.login_rate_window_seconds,
        )

    async def reset_login_rate_limit(self, identifier: str) -> None:
        await self.rate_limiter.reset(login_rate_limit(identifier))
