# topic-extractor

Local-first CLI that extracts **topics**, **keywords**, and **reading level**
from local text files through a configurable OpenAI-compatible endpoint
(default: Ollama running on `localhost:11434`). Results are saved as JSON
next to each source file. No API keys, no cloud calls, no account required.

Built and maintained by **Asdale Dynamics, LLC** — beginner-friendly AI
education, books, and practical local tools (dylanasdale.github.io).

## Install

```bash
# Clone or copy this folder, then:
pip install -e .
```

Or run without installing:

```bash
python -m topic_extractor drafts/chapter1.txt
```

## Usage

Start Ollama (default endpoint), then analyze one or more text files:

```bash
# Default endpoint (http://localhost:11434/v1) and model (llama3)
python -m topic_extractor drafts/chapter1.txt

# Analyze several files at once
python -m topic_extractor drafts/*.txt

# Custom endpoint and model (e.g. LM Studio, OpenRouter-compatible proxy)
python -m topic_extractor \
  --endpoint http://localhost:1234/v1 \
  --model qwen2.5 \
  drafts/chapter1.txt

# Save result files to a specific directory instead of next to the source
python -m topic_extractor --output-dir results drafts/chapter1.txt

# Longer timeout for large documents
python -m topic_extractor --timeout 300 drafts/chapter1.txt
```

Each input file `chapter.txt` produces `chapter.topics.json`:

```json
{
  "source": "/path/to/drafts/chapter.txt",
  "model": "llama3",
  "endpoint": "http://localhost:11434/v1",
  "extracted_at": "2026-12-12T20:00:00+00:00",
  "topics": ["Ollama", "local LLMs", "privacy"],
  "keywords": ["endpoint", "localhost", "local-first"],
  "reading_level": "Grade 8"
}
```

## Tests

Tests use a local mock endpoint — no network, no keys:

```bash
pytest
```

## Design

- **Local-first:** text never leaves your machine when you run a local endpoint such as Ollama.
- **No secrets:** no API keys are read, stored, or logged.
- **Configurable:** `--endpoint` targets any OpenAI-compatible chat/completions API.
- **Beginner-friendly:** plain JSON output, plain-English errors, one command.

## License

MIT. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.
