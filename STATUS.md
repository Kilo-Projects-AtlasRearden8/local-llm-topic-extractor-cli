# STATUS

## What was built

`topic-extractor` — a small, local-first Python CLI (v0.1.0) that reads local
text files and extracts **topics**, **keywords**, and **reading level** through
a configurable OpenAI-compatible chat/completions endpoint (default Ollama at
`http://localhost:11434/v1`, model `llama3`). Results are saved as JSON next to
each source file (`<name>.topics.json`). No API keys, no network calls to
external services, no cloud dependency.

Files:
- `topic_extractor/cli.py` — argparse CLI (`python -m topic_extractor`, plus
  `topic-extractor` console script after `pip install -e .`)
- `topic_extractor/client.py` — HTTP client for OpenAI-compatible endpoints,
  parses JSON completions, wraps failures in `LLMExtractionError`
- `topic_extractor/extractor.py` — reads text, runs extraction, writes local
  JSON results
- `topic_extractor/__init__.py`, `__main__.py` — package entry points
- `tests/` — 9 pytest tests using an offline mock endpoint (no keys, no
  network): client parsing/defaults/errors, extractor file/CLI/output-dir
  behavior
- `LICENSE` — MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- `README.md` — usage with copy-paste commands, credits Asdale Dynamics, LLC
- `idea.md` — product idea record with VERDICT: BUILD
- `.gitignore` — standard Python ignores

## How to run

```bash
pip install -e .
python -m topic_extractor drafts/chapter1.txt
python -m topic_extractor --endpoint http://localhost:1234/v1 --model qwen2.5 drafts/*.txt
```

Without installing: `python3 -m topic_extractor FILE...`

## Verification results

- `python3 -m pytest` — **9 passed** (client, extractor, CLI tests against a
  local mock endpoint; fully offline)
- `python3 -m topic_extractor --help` — runs and prints usage
- Failure path verified: unreachable endpoint returns a clear error and exit
  code 1
- No stubs, TODOs, or placeholder content in the codebase
- No `.github/workflows` files created
- LICENSE copyright line is exactly `Copyright (c) 2026 Asdale Dynamics, LLC`;
  README credits Asdale Dynamics, LLC

## Known gaps

- Requires a running OpenAI-compatible endpoint (Ollama default); the tool does
  not ship or download a model.
- Reading level comes from the LLM's own estimate; no local readability
  formula is computed.
- Console script `topic-extractor` is available after `pip install -e .`; the
  module entry point works without installation.
- Packaging was not installed with `pip` in this session; tests import the
  package directly from the working tree.
