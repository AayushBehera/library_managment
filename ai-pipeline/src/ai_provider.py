"""Unified AI provider supporting Gemini, OpenRouter, and Groq from a single API key."""

import logging
from typing import Any, Dict, List, Optional

import httpx

from .utils.config import get_settings

logger = logging.getLogger(__name__)


class AIProvider:
    """Abstracts Gemini, OpenRouter, and Groq behind a single interface."""

    def __init__(self):
        settings = get_settings()
        self.api_key = settings.ai_api_key
        self.provider = settings.ai_provider
        self.base_url = settings.ai_base_url
        self.model = settings.ai_model

        if not self.api_key:
            logger.warning("AI_API_KEY is not set; LLM features will be unavailable")

        if self.provider == "gemini":
            self._base_url = self.base_url or "https://generativelanguage.googleapis.com/v1beta"
            self._api_path = "/models/{model}:generateContent"
        elif self.provider == "openrouter":
            self._base_url = self.base_url or "https://openrouter.ai/api/v1"
            self._api_path = "/chat/completions"
        elif self.provider == "groq":
            self._base_url = self.base_url or "https://api.groq.com/openai/v1"
            self._api_path = "/chat/completions"
        else:
            raise ValueError(f"Unsupported AI provider: {self.provider}")

    def _get_model_param(self) -> str:
        if self.provider == "gemini":
            return self.model.replace(".", "/")
        return self.model

    def _build_headers(self) -> Dict[str, str]:
        if self.provider == "gemini":
            return {"Content-Type": "application/json"}
        if self.provider == "openrouter":
            return {
                "Authorization": f"Bearer {self.api_key}",
                "HTTP-Referer": "https://library-search.engine",
                "X-Title": "Library Search Engine",
                "Content-Type": "application/json",
            }
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def _build_body(self, messages: List[Dict[str, str]], **kwargs: Any) -> Dict[str, Any]:
        if self.provider == "gemini":
            contents = []
            for msg in messages:
                role = msg.get("role", "user")
                content = msg.get("content", "")
                if role == "system":
                    role = "user"
                contents.append({"role": role, "parts": [{"text": content}]})
            body: Dict[str, Any] = {"contents": contents}
            if kwargs.get("temperature") is not None:
                body["generationConfig"] = {
                    "temperature": kwargs["temperature"],
                    "maxOutputTokens": kwargs.get("max_tokens", 2048),
                }
            return body
        else:
            return {
                "model": self._get_model_param(),
                "messages": messages,
                "temperature": kwargs.get("temperature", 0.7),
                "max_tokens": kwargs.get("max_tokens", 2048),
            }

    def _build_url(self) -> str:
        if self.provider == "gemini":
            model_param = self._get_model_param()
            return f"{self._base_url}{self._api_path.format(model=model_param)}?key={self.api_key}"
        return f"{self._base_url}{self._api_path}"

    def chat(self, messages: List[Dict[str, str]], **kwargs: Any) -> str:
        """Send a chat completion request and return the model's text response."""
        if not self.api_key:
            raise RuntimeError("AI_API_KEY is not configured")

        url = self._build_url()
        headers = self._build_headers()
        body = self._build_body(messages, **kwargs)

        with httpx.Client(timeout=30) as client:
            response = client.post(url, json=body, headers=headers)
            response.raise_for_status()
            data = response.json()

        if self.provider == "gemini":
            candidates = data.get("candidates", [])
            if not candidates:
                raise RuntimeError("No response from Gemini API")
            return candidates[0]["content"]["parts"][0]["text"]
        else:
            choices = data.get("choices", [])
            if not choices:
                raise RuntimeError("No response from AI API")
            return choices[0]["message"]["content"]

    def summarize(self, text: str, max_length: int = 200) -> str:
        """Generate an abstractive summary of the given text."""
        messages = [
            {
                "role": "system",
                "content": f"You are a concise summarizer. Summarize the following text in at most {max_length} words.",
            },
            {"role": "user", "content": text},
        ]
        return self.chat(messages, temperature=0.3, max_tokens=max_length * 4)

    def explain(self, query: str, document_title: str, snippet: str) -> str:
        """Generate a human-readable explanation of why a document matches a query."""
        messages = [
            {
                "role": "system",
                "content": "You are a search relevance explainer. Explain in one sentence why the given document matches the user's query.",
            },
            {
                "role": "user",
                "content": f"Query: {query}\nDocument: {document_title}\nSnippet: {snippet}",
            },
        ]
        return self.chat(messages, temperature=0.2, max_tokens=150)


_provider_instance: Optional[AIProvider] = None


def get_ai_provider() -> AIProvider:
    """Return a singleton AIProvider instance."""
    global _provider_instance
    if _provider_instance is None:
        _provider_instance = AIProvider()
    return _provider_instance