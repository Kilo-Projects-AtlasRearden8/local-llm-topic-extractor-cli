"""Extraction orchestration: read text, call the LLM, save local JSON results."""

from __future__ import annotations

import datetime
import json
import os
from typing import Any

from .client import LLMExtractionError, LLMClient


class ExtractionError(RuntimeError):
    """Raised when reading a file or saving results fails."""


def extract_text(text: str, client: LLMClient) -> dict[str, Any]:
    """Run extraction on in-memory text using the given client."""
    return client.extract(text)


def extract_file(path: str, client: LLMClient) -> dict[str, Any]:
    """Read a local text file and return extraction results with metadata."""
    try:
        with open(path, "r", encoding="utf-8") as handle:
            text = handle.read()
    except OSError as exc:
        raise ExtractionError(f"cannot read {path}: {exc}") from exc
    data = client.extract(text)
    return {
        "source": os.path.abspath(path),
        "model": client.model,
        "endpoint": client.endpoint,
        "extracted_at": datetime.datetime.now(
            datetime.timezone.utc
        ).isoformat(),
        "topics": data["topics"],
        "keywords": data["keywords"],
        "reading_level": data["reading_level"],
    }


def save_result(result: dict[str, Any], output_dir: str | None = None) -> str:
    """Write a result dictionary to a local JSON file and return its path."""
    source = result["source"]
    base = os.path.splitext(os.path.basename(source))[0]
    out_name = base + ".topics.json"
    out_dir = output_dir or os.path.dirname(source)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, out_name)
    try:
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
    except OSError as exc:
        raise ExtractionError(f"cannot write {out_path}: {exc}") from exc
    return out_path
