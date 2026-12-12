"""CLI tests using the offline mock endpoint."""

from __future__ import annotations

import os

import pytest

from topic_extractor.cli import main


def test_cli_writes_result_file(tmp_path, mock_endpoint):
    source = tmp_path / "draft.txt"
    source.write_text("Ollama runs local LLMs with one command.", encoding="utf-8")

    status = main(
        [
            "--endpoint",
            mock_endpoint,
            "--model",
            "llama3",
            str(source),
        ]
    )

    assert status == 0
    out_path = tmp_path / "draft.topics.json"
    assert out_path.exists()
    import json

    with open(out_path, "r", encoding="utf-8") as handle:
        saved = json.load(handle)
    assert saved["reading_level"] == "Grade 8"


def test_cli_missing_file_returns_nonzero(tmp_path, mock_endpoint):
    missing = tmp_path / "nope.txt"
    status = main(["--endpoint", mock_endpoint, str(missing)])
    assert status != 0
