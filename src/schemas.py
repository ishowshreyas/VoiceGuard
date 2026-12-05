
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, model_validator


class TranscriptTurn(BaseModel):
    role: Literal["customer", "agent"]
    text: str = Field(min_length=1, max_length=10000)
    timestamp: datetime


class CallRecord(BaseModel):
    call_id: UUID
    agent_id: str = Field(min_length=1, max_length=100)
    session_id: str = Field(min_length=1, max_length=100)

    started_at: datetime
    ended_at: datetime

    transcript: list[TranscriptTurn] = Field(
        min_length=1,
        max_length=1000
    )

    @model_validator(mode="after")
    def validate_call(self):
        if self.ended_at <= self.started_at:
            raise ValueError("Call end must be after call start")

        previous = self.started_at

        for turn in self.transcript:
            if turn.timestamp < self.started_at:
                raise ValueError("Turn occurs before call start")

            if turn.timestamp > self.ended_at:
                raise ValueError("Turn occurs after call end")

            if turn.timestamp < previous:
                raise ValueError("Transcript must be chronological")

            previous = turn.timestamp

        return self
