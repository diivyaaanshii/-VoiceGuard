from pydantic import BaseModel
from typing import Any
from src.ingestion.processor import Turn

class AuditRequest(BaseModel):
    call_id: str
    agent_id: str
    turns: list[Turn]
    metadata: dict[str, Any] = {}

class BatchRequest(BaseModel):
    calls: list[AuditRequest]
