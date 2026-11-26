from knowledge.retrieval import retrieve_documents
from schemas.ticket import TicketCreate
from services.ticket import create_ticket
from pydantic import ValidationError

def search_knowledge_base(
    query: str,
    k: int = 30,
    top_k: int = 3,
) -> dict:
    documents = retrieve_documents(
        query,
        k=k,
        top_k=top_k,
    )

    results = []

    for document in documents:
        results.append(
            {
                "question": document["metadata"].get(
                    "question",
                    "",
                ),
                "content": document["document"],
                "score": document["score"],
            }
        )

    return {
        "results": results,
    }



CREATE_TICKET_TOOL = {
    "type": "function",
    "function": {
        "name": "create_ticket",
        "description": (
            "Create a technical support ticket when the AI "
            "cannot reliably solve the user's problem."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": (
                        "A short title describing the user's issue."
                    ),
                    "minLength": 3,
                    "maxLength": 150,
                },
                "description": {
                    "type": "string",
                    "description": (
                        "A detailed description of the user's issue. "
                        "Only include information provided by the user. "
                        "Do not invent technical details."
                    ),
                    "minLength": 5,
                    "maxLength": 2000,
                },
            },
            "required": [
                "title",
                "description",
            ],
            "additionalProperties": False,
        },
    },
}




def create_ticket_tool(
    db,
    conversation_id: int,
    title: str,
    description: str,
) -> dict:
    # 1. Validate the argument types.
    if not isinstance(title, str) or not isinstance(description, str):
        return {
            "success": False,
            "error": "INVALID_ARGUMENT_TYPE",
        }

    # 2. Remove leading and trailing whitespace.
    title = title.strip()
    description = description.strip()

    # 3. Validate ticket data using Pydantic.
    try:
        ticket_data = TicketCreate(
            conversation_id=conversation_id,
            title=title,
            description=description,
            category="GENERAL",
        )
    except ValidationError:
        return {
            "success": False,
            "error": "INVALID_TICKET_DATA",
        }

    # 4. Execute the actual business operation.
    ticket = create_ticket(
        db,
        ticket_data,
    )

    # 5. Handle business-level failure.
    if ticket is None:
        return {
            "success": False,
            "error": "CONVERSATION_NOT_FOUND",
        }

    # 6. Return the actual persisted ticket information.
    return {
        "success": True,
        "ticket_id": ticket.id,
        "status": ticket.status,
        "priority": ticket.priority,
        "category": ticket.category,
    }
TOOL_FUNCTIONS = {
    "create_ticket": create_ticket_tool,
}