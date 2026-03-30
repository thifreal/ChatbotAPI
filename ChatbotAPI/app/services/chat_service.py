"""
Chat service with Azure OpenAI integration.
"""
from typing import List, Dict, Any
from app.config import get_settings


class ChatService:
    """Chat service that calls Azure OpenAI API."""

    def __init__(self):
        self.settings = get_settings()

        # Check if API key is configured
        if not self.settings.openai_api_key:
            raise RuntimeError(
                "AZURE_OPENAI_API_KEY is not set. "
                "Please check your environment configuration."
            )

        # Import Azure OpenAI client (lazy import)
        from openai import AzureOpenAI
        self._client = AzureOpenAI(
            api_key=self.settings.openai_api_key,
            api_version=self.settings.api_version,
            azure_endpoint=self.settings.endpoint
        )

    def _messages(self, user_text: str) -> List[Dict[str, Any]]:
        """
        Build the messages array for OpenAI.
        Includes a system prompt to set the assistant's behavior.
        """
        return [
            {
                "role": "system",
                "content": (
                    "You are a helpful and concise assistant. "
                    "Answer accurately and briefly unless the user asks for detail."
                )
            },
            {
                "role": "user",
                "content": user_text
            }
        ]

    def generate_reply(self, user_message: str) -> dict:
        """
        Generate a reply using Azure OpenAI API.

        Returns:
            dict with 'model' and 'reply' keys
        """
        # Validate input
        text = (user_message or "").strip()
        if not text:
            return {
                "model": self.settings.openai_model,
                "reply": "Please enter a message and I'll do my best to help."
            }

        try:
            # Call Azure OpenAI API
            response = self._client.chat.completions.create(
                model=self.settings.openai_model,
                messages=self._messages(text),
                max_tokens=self.settings.max_tokens,
                temperature=self.settings.temperature
            )

            # Extract the reply
            content = ""
            if response and getattr(response, "choices", None):
                first_choice = response.choices[0]
                if getattr(first_choice, "message", None):
                    content = (first_choice.message.content or "").strip()

            # Fallback if no content
            if not content:
                content = "I couldn't generate a response. Please try rephrasing."

            return {
                "model": self.settings.openai_model,
                "reply": content
            }

        except Exception as e:
            # Handle API errors gracefully
            return {
                "model": self.settings.openai_model,
                "reply": f"Error calling Azure OpenAI API: {e}"
            }
