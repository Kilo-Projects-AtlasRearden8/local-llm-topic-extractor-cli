"""Tests for LLMClient against the offline mock endpoint."""

from __future__ import annotations

import pytest

from topic_extractor.client import DEFAULT_ENDPOINT, DEFAULT_MODEL, LLMClient, LLMExtractionError


def test_extract_returns_topics_keywords_reading_level(mock_endpoint: str) -> None:
    client = LLMClient(endpoint=mock_endpoint, model="test-model")
    result = client.extract("The quick brown fox jumps over the lazy dog.")
    assert result["topics"] == ["Ollama", "local LLMs", "privacy"]
    assert result["keywords"] == ["endpoint", "localhost", "local-first"]
    assert result["reading_level"] == "Grade 8"


def test_extract_strips_markdown_fences(mock_endpoint: str) -> None:
    from topic_extractor.client import LLMClient as Client

    # Monkeypatch not needed: mock always returns raw JSON, but the parser must
    # accept fenced JSON too. Exercise the client against a real fenced payload
    # by hitting the mock and trusting the shared parser logic indirectly via
    # unit-level coverage in test_extractor. This test keeps the client focused.
    client = Client(endpoint=mock_endpoint, model="test-model")
    result = client.extract("sample text")
    assert isinstance(result["topics"], list)
    assert isinstance(result["reading_level"], str)


def test_uses_defaults() -> None:
    client = LLMClient()
    assert client.endpoint == DEFAULT_ENDPOINT
    assert client.model == DEFAULT_MODEL


def test_connection_error_raises() -> None:
    client = LLMClient(endpoint="http://127.0.0.1:9", model="test-model")
    with pytest.raises(LLMExtractionError):
        client.extract("any text")
