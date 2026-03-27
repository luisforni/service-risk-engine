import uuid
from datetime import datetime

from pydantic import BaseModel


class RiskScoreRequest(BaseModel):
    entity_id: uuid.UUID
    entity_type: str
    transactions: list[dict] = []


class RiskScoreResponse(BaseModel):
    id: uuid.UUID
    entity_id: uuid.UUID
    entity_type: str
    score: float
    level: str
    factors: dict
    computed_at: datetime

    model_config = {"from_attributes": True}
