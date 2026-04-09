# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI English Coach — an intelligent English learning agent that uses learner-provided textbooks (New Concept English, Grammar New Thinking) as its teaching blueprint. It provides a full teaching loop: assessment → planning → instruction → practice → spaced repetition review → dynamic adjustment.

**Language**: Python 3.14, Windows
**Documentation**: DESIGN.md and PROGRESS.md are in Chinese; code identifiers in English.
**Status**: Phase 0 complete. Phases 1-7 not started. See PROGRESS.md for task-level tracking.

## Commands

```bash
# Activate venv
source venv/Scripts/activate        # bash
venv\Scripts\activate               # PowerShell

# Run app
python main.py                      # CLI chat with LLM
python main.py path/to/config.yaml  # with specific config

# Tests
python -m pytest tests/ -v          # all tests
python -m pytest tests/test_llm.py -v  # single test file

# Install dependencies
pip install -r requirements.txt
```

## Architecture

### LLM Abstraction Layer (`src/llm/`)

All LLM access goes through `LLMProvider` abstract base class (`src/llm/base.py`) with three methods: `chat()`, `generate()`, `get_context_limit()`. Returns `LLMResponse` dataclass.

Four providers in `src/llm/providers/`:
- **OllamaProvider** — local via httpx (default)
- **ClaudeProvider** — anthropic SDK (lazy import)
- **OpenAIProvider** — openai SDK (lazy import), used for OpenAI-compatible APIs like Zhipu GLM
- **CustomProvider** — any OpenAI-compatible endpoint via httpx

Factory: `create_llm_provider(config_dict)` in `src/llm/__init__.py`.

### Config System (`src/config.py`)

Loads YAML (default `config.yaml`, or `COACH_CONFIG` env var). Sections as attributes: `config.llm`, `config.embedding`, etc. Dot-path access: `config.get("llm.provider")`.

**`config.yaml` is gitignored.** Template at `config.example.yaml`. Never commit API keys.

### Phased Development

8 phases, each must be independently runnable and testable:

| Phase | Module | Status |
|-------|--------|--------|
| 0 | Foundation: config, LLM abstraction | Done |
| 1 | Textbook processing: PDF → structured JSON (`src/textbook/`) | Not started |
| 1.5 | Embedding & RAG: FAISS index, vector search (`embed_tool/`, `src/embedding/`, `src/retrieval/`) | Not started |
| 2 | Single lesson teaching (`src/teaching/`) | Not started |
| 3 | Assessment + planning (`src/assessment/`, `src/planning/`, `src/storage/`) | Not started |
| 4 | Progress tracking (`src/tracking/`) | Not started |
| 5 | Spaced repetition review, SM-2 algorithm (`src/review/`) | Not started |
| 6 | Error tracking + weak point analysis (`src/error_tracking/`) | Not started |
| 7 | Dynamic plan adjustment (`src/adjustment/`) | Not started |

Key separation: **Phase 1.5 embedding build runs on server** as standalone `embed_tool/` CLI. Produces FAISS index files that are copied to local `data/index/`. Runtime queries use API embedding, not local model. Same embedding model must be used for both build and query.

### Key Tech Choices

- **OCR**: RapidOCR (ONNX) for scanned PDFs — lightweight, offline, Chinese+English
- **Vector store**: FAISS — file-based, portable
- **Database**: SQLite — single file, no external service
- **Spaced repetition**: Modified SM-2 algorithm covering vocabulary, grammar, sentence patterns, reading comprehension

## Git Conventions

Conventional commits: `feat:`, `fix:`, `docs:`, `refactor:`, `test:` prefixes.
Update PROGRESS.md task statuses when completing work. Commit progress updates separately.

## Design Reference

Full system design with module details, database schema, data structures, and SM-2 algorithm: see `DESIGN.md`.
