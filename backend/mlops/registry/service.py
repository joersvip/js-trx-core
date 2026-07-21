import uuid
from sqlalchemy.future import select
from database.session import AsyncSessionLocal
from models.mlops import ModelRegistry, ModelVersion

class ModelRegistryService:
    async def register_model(self, name: str, algorithm: str, owner: str):
        async with AsyncSessionLocal() as session:
            model = ModelRegistry(
                uuid=str(uuid.uuid4()),
                name=name,
                algorithm=algorithm,
                owner=owner
            )
            session.add(model)
            await session.commit()
            await session.refresh(model)
            return model

    async def register_version(self, model_id: int, version: str, hash: str, metrics: dict):
        async with AsyncSessionLocal() as session:
            model_version = ModelVersion(
                model_id=model_id,
                version=version,
                hash=hash,
                status="inactive",
                performance_metrics=metrics
            )
            session.add(model_version)
            await session.commit()
            return model_version

model_registry_service = ModelRegistryService()
