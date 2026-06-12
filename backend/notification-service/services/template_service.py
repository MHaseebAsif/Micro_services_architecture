from uuid import UUID

from models.notification_models import NotificationTemplate
from schemas.notification_schemas import TemplateCreate, TemplateUpdate
from shared.exceptions.base_exceptions import ConflictError, NotFoundError


class TemplateService:
    async def create_template(self, data: TemplateCreate) -> NotificationTemplate:
        existing = await NotificationTemplate.get_or_none(name=data.name)
        if existing:
            raise ConflictError(f"Template '{data.name}' already exists")
        return await NotificationTemplate.create(
            name=data.name,
            channel=data.channel,
            subject=data.subject,
            body_template=data.body_template,
        )

    async def get_template(self, template_id: UUID) -> NotificationTemplate:
        template = await NotificationTemplate.get_or_none(id=template_id)
        if template is None:
            raise NotFoundError("Template not found")
        return template

    async def get_template_by_name(self, name: str) -> NotificationTemplate | None:
        return await NotificationTemplate.get_or_none(name=name)

    async def list_templates(self) -> list[NotificationTemplate]:
        return await NotificationTemplate.all().order_by("name")

    async def update_template(self, template_id: UUID, data: TemplateUpdate) -> NotificationTemplate:
        template = await self.get_template(template_id)
        if data.name is not None and data.name != template.name:
            existing = await NotificationTemplate.get_or_none(name=data.name)
            if existing:
                raise ConflictError(f"Template '{data.name}' already exists")
            template.name = data.name
        if data.channel is not None:
            template.channel = data.channel
        if data.subject is not None:
            template.subject = data.subject
        if data.body_template is not None:
            template.body_template = data.body_template
        await template.save()
        return template

    async def delete_template(self, template_id: UUID) -> None:
        template = await self.get_template(template_id)
        await template.delete()

    def render_template(self, template: NotificationTemplate, context: dict[str, str]) -> tuple[str, str]:
        body = template.body_template
        subject = template.subject or template.name
        for key, value in context.items():
            placeholder = "{" + key + "}"
            body = body.replace(placeholder, value)
            subject = subject.replace(placeholder, value)
        return subject, body
