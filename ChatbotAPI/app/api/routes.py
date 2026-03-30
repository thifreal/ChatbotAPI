"""
API routes for the chatbot.
TODO: Learners will add proper error handling.
"""
import os
from pathlib import Path
from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi import HTTPException


from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import ChatService
from app.config import get_settings

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
def home(request: Request):
    """Serve the chat UI."""
    settings = get_settings()
    need_key = not settings.openai_api_key or settings.openai_api_key.strip() == ""

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "need_key": need_key,
            "result": "Waiting for a request…"
        }
    )


@router.post("/save_key")
async def save_key(request: Request, AZURE_OPENAI_API_KEY: str = Form(...)):
    """Save the API key to the .env file."""
    env_path = Path(".env")

    # Read existing .env content
    if env_path.exists():
        content = env_path.read_text()
        lines = content.split("\n")
    else:
        lines = []

    # Update or add the AZURE_OPENAI_API_KEY line
    key_found = False
    for i, line in enumerate(lines):
        if line.startswith("AZURE_OPENAI_API_KEY="):
            lines[i] = f"AZURE_OPENAI_API_KEY={AZURE_OPENAI_API_KEY}"
            key_found = True
            break

    if not key_found:
        lines.insert(0, f"AZURE_OPENAI_API_KEY={AZURE_OPENAI_API_KEY}")

    # Write back to .env
    env_path.write_text("\n".join(lines))

    # Clear the settings cache to reload with new key
    get_settings.cache_clear()

    # Reload environment variables
    os.environ["AZURE_OPENAI_API_KEY"] = AZURE_OPENAI_API_KEY

    # Redirect to home page
    return RedirectResponse(url="/", status_code=303)


@router.post("/ask", response_class=HTMLResponse)
async def ask(request: Request, mode: str = Form(...), text: str = Form(...)):
    """Handle the ask form submission."""
    settings = get_settings()

    # For now, return a simple response
    # TODO: Implement actual LangChain logic for different modes
    result = f"Mode: {mode}\nInput: {text}\n\nThis will be implemented with LangChain logic."

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "need_key": False,
            "mode": mode,
            "text": text,
            "result": result
        }
    )


@router.get("/health")
def health() -> dict:
    """Enhanced health check with timestamp and version."""
    from datetime import datetime
    return {
        "status": "ok",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }
@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    """Chat endpoint with enhanced error handling."""
    try:
        svc = ChatService()
        result = svc.generate_reply(payload.message)
        return ChatResponse(**result)

    except RuntimeError as e:
        # Configuration errors
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        # Log the error for debugging
        import logging
        logging.error(f"Chat endpoint error: {e}", exc_info=True)

        raise HTTPException(
            status_code=500,
            detail={
                "error": "internal_error",
                "message": "An unexpected error occurred. Please try again.",
                "details": str(e) if __debug__ else None  # Only in dev mode
            }
        )
