# Baseline Testability Update — 2026-11-25

## Deterministic baseline

- Added pytest unit and integration markers plus fake retriever, provider, and scanner-node fixtures.
- Added an application factory that accepts retriever and workflow factories for lifecycle tests.
- Added graph node injection so graph compilation does not import or initialize FAISS, Ollama, or LLM Guard scanners.
- Added `python scripts/quality.py` to run formatting, linting, tests, and Python compilation in one deterministic command.

## Verification commands

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m compileall -q src
.\.venv\Scripts\python.exe scripts\quality.py
```

## Result

The smoke tests run with fakes only. They do not require network access, a FAISS index, an Ollama service, or model downloads.
