from typing import Any
from pydantic import BaseModel, Field, ValidationError, field_validator

class Turn(BaseModel):
    speaker: str
    text: str = Field(min_length=1, max_length=12000)

    @field_validator("speaker")
    @classmethod
    def valid_speaker(cls, value: str) -> str:
        value = value.strip().lower()
        if value not in {"agent", "customer", "system"}:
            raise ValueError("speaker must be agent, customer, or system")
        return value

class CallTranscript(BaseModel):
    call_id: str = Field(min_length=1, max_length=128)
    agent_id: str = Field(min_length=1, max_length=128)
    turns: list[Turn] = Field(min_length=1, max_length=500)
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("call_id", "agent_id")
    @classmethod
    def strip_ids(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("identifier cannot be blank")
        return value

    def agent_text(self) -> str:
        return "\n".join(t.text for t in self.turns if t.speaker == "agent")

def parse_call(raw: dict) -> CallTranscript:
    return CallTranscript.model_validate(raw)
