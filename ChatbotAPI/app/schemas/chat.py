from pydantic import BaseModel, Field
from typing import Optional


class ChatRequest(BaseModel):
    """Incoming chat request from the user."""
    user_id: Optional[str] = Field(
        default=None,
        description="Optional user identifier for tracking or personalization."
    )
    message: str = Field(
        min_length=1,
        description="User's message or question (must not be empty)."
    )


class ChatResponse(BaseModel):
    """Chatbot response returned to the user."""
    model: str = Field(
        description="AI model used to generate the response (e.g., gpt-4o-mini)."
    )
    reply: str = Field(
        min_length=1,
        description="The chatbot's response text (always non-empty)."
    )
