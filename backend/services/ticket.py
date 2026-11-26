from sqlalchemy import select
from sqlalchemy.orm import Session

from models.conversation import Conversation
from models.ticket import Ticket
from schemas.ticket import TicketCreate, TicketUpdate
from enum import Enum

def create_ticket(
    db: Session,
    ticket_data: TicketCreate,
):
    # Check whether the conversation exists
    statement = select(Conversation).where(
        Conversation.id == ticket_data.conversation_id
    )

    conversation = db.execute(
        statement
    ).scalar_one_or_none()

    if conversation is None:
        return None

    ticket = Ticket(
        conversation_id=ticket_data.conversation_id,
        title=ticket_data.title,
        description=ticket_data.description,
        priority=ticket_data.priority.value,
        category=ticket_data.category,
        status="OPEN",
    )

    try:
        db.add(ticket)
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(ticket)
    return ticket


def get_ticket(
    db: Session,
    ticket_id: int,
):
    statement = select(Ticket).where(
        Ticket.id == ticket_id
    )

    return db.execute(
        statement
    ).scalar_one_or_none()


def get_tickets(
    db: Session,
):
    statement = (
        select(Ticket)
        .order_by(Ticket.created_at.desc())
    )

    return db.execute(
        statement
    ).scalars().all()


def update_ticket(
    db: Session,
    ticket_id: int,
    ticket_data: TicketUpdate,
):
    ticket = get_ticket(
        db,
        ticket_id,
    )

    if ticket is None:
        return None

    update_data = ticket_data.model_dump(
        exclude_unset=True
    )

    for field, value in update_data.items():
        if isinstance(value, Enum):
            value = value.value

        setattr(ticket, field, value)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    db.refresh(ticket)

    return ticket