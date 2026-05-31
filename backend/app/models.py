from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class IntentType(str, Enum):
    CREATE_TICKET = "CREATE_TICKET"
    CHECK_STATUS = "CHECK_STATUS"
    POLICY_QUESTION = "POLICY_QUESTION"
    GENERAL_FAQ = "GENERAL_FAQ"


class TicketStatus(str, Enum):
    NEW = "New"
    ASSIGNED = "Assigned"
    IN_PROGRESS = "In Progress"
    RESOLVED = "Resolved"


class IntentRequest(BaseModel):
    text: str = Field(min_length=1)


class IntentResponse(BaseModel):
    intent: IntentType
    confidence: float = Field(ge=0, le=1)
    extracted_ticket_id: str | None = None


class CreateTicketRequest(BaseModel):
    issue: str = Field(min_length=3)
    tenant: str = Field(default="Demo Tenant", min_length=2)
    priority: str = Field(default="Normal")


class TicketRecord(BaseModel):
    id: str
    tenant: str
    issue: str
    status: TicketStatus
    technician: str | None = None
    eta: str | None = None
    priority: str = "Normal"
    created_at: datetime


class QARequest(BaseModel):
    question: str = Field(min_length=3)


class QAResponse(BaseModel):
    answer: str
    sources: list[str] = Field(default_factory=list)


class ChatRequest(BaseModel):
    text: str = Field(min_length=1)
    tenant: str = Field(default="Demo Tenant")


class ChatResponse(BaseModel):
    intent: IntentType
    response_text: str
    ticket: TicketRecord | None = None
    sources: list[str] = Field(default_factory=list)
    needs_clarification: bool = False
