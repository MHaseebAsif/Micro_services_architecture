from uuid import UUID, uuid4

from helpers.request_context import get_tenant_id
from models.document_models import Collection
from schemas.collection_schemas import CollectionCreateRequest, CollectionUpdateRequest
from shared.exceptions.base_exceptions import NotFoundError, ValidationError


class CollectionService:
    async def create_collection(self, data: CollectionCreateRequest) -> Collection:
        tenant_id = get_tenant_id()

        if data.parent_id is not None:
            parent = await Collection.get_or_none(id=data.parent_id, tenant_id=tenant_id)
            if parent is None:
                raise NotFoundError("Parent collection not found")

        return await Collection.create(
            id=uuid4(),
            tenant_id=tenant_id,
            name=data.name,
            description=data.description,
            parent_id=data.parent_id,
        )

    async def list_collections(self, limit: int = 50, offset: int = 0) -> tuple[list[Collection], int]:
        tenant_id = get_tenant_id()
        query = Collection.filter(tenant_id=tenant_id)
        total = await query.count()
        collections = await query.order_by("name").offset(offset).limit(limit)
        return collections, total

    async def get_collection(self, collection_id: UUID) -> Collection:
        tenant_id = get_tenant_id()
        collection = await Collection.get_or_none(id=collection_id, tenant_id=tenant_id)
        if collection is None:
            raise NotFoundError("Collection not found")
        return collection

    async def update_collection(self, collection_id: UUID, data: CollectionUpdateRequest) -> Collection:
        tenant_id = get_tenant_id()
        collection = await Collection.get_or_none(id=collection_id, tenant_id=tenant_id)
        if collection is None:
            raise NotFoundError("Collection not found")

        if data.parent_id is not None:
            if data.parent_id == collection_id:
                raise ValidationError("Collection cannot be its own parent")
            parent = await Collection.get_or_none(id=data.parent_id, tenant_id=tenant_id)
            if parent is None:
                raise NotFoundError("Parent collection not found")

        update_data = data.model_dump(exclude_unset=True)
        if update_data:
            await collection.update_from_dict(update_data).save()
        return collection

    async def delete_collection(self, collection_id: UUID) -> None:
        tenant_id = get_tenant_id()
        collection = await Collection.get_or_none(id=collection_id, tenant_id=tenant_id)
        if collection is None:
            raise NotFoundError("Collection not found")
        await collection.delete()
