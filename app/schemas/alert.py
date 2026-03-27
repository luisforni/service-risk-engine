import uuid
from datetime import datetime

from pydantic import BaseModel


class AlertRead(BaseModel):
    id: uuid.UUID
    risk_score_id: uuid.UUID
    entity_id: uuid.UUID
    message: str
    severity: str
    is_resolved: bool
    resolved_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class AlertFilter(BaseModel):
    entity_id: uuid.UUID | None = None
    severity: str | None = None
    is_resolved: bool | None = None
