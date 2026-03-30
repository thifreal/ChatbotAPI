"""
FastAPI application entry point.
This file sets up the FastAPI app and includes the router.
"""
from fastapi import FastAPI
from app.api.routes import router

# Create FastAPI app
app = FastAPI(
    title="Chatbot API",
    description="A simple chatbot API built with FastAPI",
    version="1.0.0"
)

# Include the router
app.include_router(router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
