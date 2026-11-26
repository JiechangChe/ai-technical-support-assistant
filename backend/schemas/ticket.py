from datetime import datetime

from enum import Enum

from pydantic import BaseModel, Field, ConfigDict


class TicketPriority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class TicketCreate(BaseModel):
    conversation_id: int = Field(gt=0)
    title: str = Field(min_length=3, max_length=150)
    description: str = Field(min_length=5, max_length=2000)
    priority: TicketPriority = TicketPriority.MEDIUM
    category: str | None = None


class TicketUpdate(BaseModel):
    status: str | None = None
    priority: TicketPriority | None = None
    category: str | None = None
    assigned_to: str | None = None

class TicketResponse(BaseModel):
    id: int
    conversation_id: int
    title: str
    description: str
    status: str
    priority: str
    category: str | None
    assigned_to: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True
    }