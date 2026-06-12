from helpers.event_consumer import setup_consumer
from models.user_models import UserProfile
from shared.events.auth_events import UserCreatedEvent, UserRegisteredEvent


class EventConsumerService:
    async def handle_user_registered(self, payload: dict) -> None:
        event = UserRegisteredEvent.model_validate(payload)
        await self._create_profile(event.user_id, event.email, event.full_name, event.tenant_id)

    async def handle_user_created(self, payload: dict) -> None:
        event = UserCreatedEvent.model_validate(payload)
        await self._create_profile(event.user_id, event.email, event.full_name, event.tenant_id)

    async def _create_profile(
        self,
        user_id,
        email: str,
        full_name: str,
        tenant_id,
    ) -> None:
        if await UserProfile.filter(id=user_id).exists():
            return

        await UserProfile.create(
            id=user_id,
            email=email,
            full_name=full_name or "",
            tenant_id=tenant_id,
        )

    async def start(self) -> None:
        await setup_consumer("user.created", "user-service", self.handle_user_created)
        await setup_consumer("user.registered", "user-service", self.handle_user_registered)
