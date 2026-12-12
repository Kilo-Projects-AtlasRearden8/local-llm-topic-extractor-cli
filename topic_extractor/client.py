"""Client for a local OpenAI-compatible chat/completions endpoint."""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from typing import Any

DEFAULT_ENDPOINT = "http://localhost:11434/v1"
DEFAULT_MODEL = "llama3"
DEFAULT_TIMEOUT = 60.0

_SYSTEM_PROMPT = (
    "You analyze text and return a single JSON object with exactly three keys: "
    '"topics" (a list of short topic strings), "keywords" (a list of keyword strings), '
    'and "reading_level" (a short plain-English reading-level estimate, e.g. "Grade 8"). '
    "Return only the JSON object, nothing else."
)

_USER_TEMPLATE = (
    "Analyze the following text and return topics, keywords, and reading level as JSON.\n\n"
    "TEXT:\n{text}\n"
)


class LLMExtractionError(RuntimeError):
    """Raised when the LLM endpoint cannot be reached or returns unusable output."""


class LLMClient:
    """Small HTTP client for OpenAI-compatible chat/completions endpoints."""

    def __init__(
        self,
        endpoint: str = DEFAULT_ENDPOINT,
        model: str = DEFAULT_MODEL,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self.endpoint = endpoint.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.chat_url = f"{self.endpoint}/chat/completions"

    def extract(self, text: str) -> dict[str, Any]:
        """Send text to the endpoint and return parsed extraction results."""
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": _USER_TEMPLATE.format(text=text)},
            ],
            "temperature": 0.2,
            "stream": False,
        }
        data = json.dumps(payload).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        request = urllib.request.Request(
            self.chat_url, data=data, headers=headers, method="POST"
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")
            raise LLMExtractionError(
                f"endpoint {self.chat_url} returned HTTP {exc.code}: {detail}"
            ) from exc
        except urllib.error.URLError as exc:
            raise LLMExtractionError(
                f"cannot reach endpoint {self.chat_url}: {exc}"
            ) from exc
        try:
            envelope = json.loads(body)
        except json.JSONDecodeError as exc:
            raise LLMExtractionError(
                f"endpoint {self.chat_url} returned invalid JSON: {exc}"
            ) from exc
        content = (
            envelope.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
        )
        if not isinstance(content, str) or not content.strip():
            raise LLMExtractionError(
                f"endpoint {self.chat_url} returned an empty completion"
            )
        return self._parse(content)

    @staticmethod
    def _parse(content: str) -> dict[str, Any]:
        match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", content, re.DOTALL)
        json_text = match.group(1) if match else content
        start = json_text.find("{")
        end = json_text.rfind("}")
        if start == -1 or end == -1 or end < start:
            raise LLMExtractionError(f"no JSON object in completion: {content!r}")
        try:
            data = json.loads(json_text[start : end + 1])
        except json.JSONDecodeError as exc:
            raise LLMExtractionError(
                f"completion contained invalid JSON: {exc}"
            ) from exc
        if not isinstance(data, dict):
            raise LLMExtractionError("completion JSON is not an object")
        topics = data.get("topics", [])
        keywords = data.get("keywords", [])
        reading_level = data.get("reading_level")
        if not isinstance(topics, list) or not isinstance(keywords, list):
            raise LLMExtractionError("topics and keywords must be lists")
        if reading_level is None:
            raise LLMExtractionError("reading_level missing from completion")
        return {
            "topics": [str(topic) for topic in topics],
            "keywords": [str(keyword) for keyword in keywords],
            "reading_level": str(reading_level),
        }
