"""Command-line interface for topic_extractor."""

from __future__ import annotations

import argparse
import sys
from typing import Sequence

from .client import DEFAULT_ENDPOINT, DEFAULT_MODEL, DEFAULT_TIMEOUT, LLMExtractionError
from .extractor import ExtractionError, extract_file, save_result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="topic-extractor",
        description=(
            "Extract topics, keywords, and reading level from local text files "
            "through a local OpenAI-compatible endpoint (default Ollama). "
            "Results are saved as JSON next to each source file."
        ),
    )
    parser.add_argument(
        "files",
        nargs="+",
        help="Text files to analyze",
    )
    parser.add_argument(
        "--endpoint",
        default=DEFAULT_ENDPOINT,
        help="OpenAI-compatible base URL (default: %(default)s)",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help="Model name (default: %(default)s)",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Directory for result files (default: next to each source file)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT,
        help="Request timeout in seconds (default: %(default)s)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    from .client import LLMClient

    client = LLMClient(endpoint=args.endpoint, model=args.model, timeout=args.timeout)
    status = 0
    for path in args.files:
        try:
            result = extract_file(path, client)
            out_path = save_result(result, args.output_dir)
            print(
                f"{path} -> {out_path} "
                f"(topics={len(result['topics'])}, "
                f"keywords={len(result['keywords'])}, "
                f"reading_level={result['reading_level']})"
            )
        except (ExtractionError, LLMExtractionError) as exc:
            print(f"error: {path}: {exc}", file=sys.stderr)
            status = 1
    return status
