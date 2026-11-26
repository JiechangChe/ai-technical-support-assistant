from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.database import get_db
from schemas.ticket import (
    TicketCreate,
    TicketResponse,
    TicketUpdate,
)
from services.ticket import (
    create_ticket,
    get_ticket,
    get_tickets,
    update_ticket,
)


router = APIRouter(
    prefix="/tickets",
    tags=["tickets"],
)


@router.post(
    "/",
    response_model=TicketResponse,
)
def create_ticket_endpoint(
    ticket_data: TicketCreate,
    db: Session = Depends(get_db),
):
    ticket = create_ticket(
        db,
        ticket_data,
    )

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found",
        )

    return ticket


@router.get(
    "/",
    response_model=list[TicketResponse],
)
def get_tickets_endpoint(
    db: Session = Depends(get_db),
):
    return get_tickets(db)


@router.get(
    "/{ticket_id}",
    response_model=TicketResponse,
)
def get_ticket_endpoint(
    ticket_id: int,
    db: Session = Depends(get_db),
):
    ticket = get_ticket(
        db,
        ticket_id,
    )

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found",
        )

    return ticket


@router.patch(
    "/{ticket_id}",
    response_model=TicketResponse,
)
def update_ticket_endpoint(
    ticket_id: int,
    ticket_data: TicketUpdate,
    db: Session = Depends(get_db),
):
    ticket = update_ticket(
        db,
        ticket_id,
        ticket_data,
    )

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found",
        )

    return ticket