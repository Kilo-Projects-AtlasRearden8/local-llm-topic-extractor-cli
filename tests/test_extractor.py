"""End-to-end extraction tests using the offline mock endpoint."""

from __future__ import annotations

import json
import os

import pytest

from topic_extractor.client import LLMClient
from topic_extractor.extractor import extract_file, save_result


SAMPLE_TEXT = (
    "Ollama lets you run large language models on your own computer. "
    "It is private, local, and free. Beginners can start with a single command."
)


def test_extract_file_writes_json_next_to_source(tmp_path, mock_endpoint):
    source = tmp_path / "chapter.txt"
    source.write_text(SAMPLE_TEXT, encoding="utf-8")

    client = LLMClient(endpoint=mock_endpoint, model="ollama-model")
    result = extract_file(str(source), client)

    assert result["source"] == os.path.abspath(str(source))
    assert result["model"] == "ollama-model"
    assert result["endpoint"] == mock_endpoint
    assert result["topics"] == ["Ollama", "local LLMs", "privacy"]
    assert result["keywords"] == ["endpoint", "localhost", "local-first"]
    assert result["reading_level"] == "Grade 8"
    assert "extracted_at" in result

    out_path = save_result(result)
    assert os.path.exists(out_path)
    assert os.path.basename(out_path) == "chapter.topics.json"

    with open(out_path, "r", encoding="utf-8") as handle:
        saved = json.load(handle)
    assert saved["topics"] == result["topics"]
    assert saved["reading_level"] == result["reading_level"]


def test_output_dir_option(tmp_path, mock_endpoint):
    source = tmp_path / "notes" / "draft.txt"
    source.parent.mkdir(parents=True)
    source.write_text(SAMPLE_TEXT, encoding="utf-8")
    out_dir = tmp_path / "results"

    client = LLMClient(endpoint=mock_endpoint, model="ollama-model")
    result = extract_file(str(source), client)
    out_path = save_result(result, output_dir=str(out_dir))

    assert out_path.startswith(str(out_dir))
    assert os.path.exists(out_path)


def test_missing_file_raises(tmp_path, mock_endpoint):
    client = LLMClient(endpoint=mock_endpoint, model="ollama-model")
    with pytest.raises(Exception):
        extract_file(str(tmp_path / "does-not-exist.txt"), client)



