# TimeRAG: ask documents what was true on a given date
Ordinary RAG can mix old and new rules. TimeRAG stores when each section was valid,
filters by date before ranking, cites sources, refuses when unsure and shows what changed.

Flow: versioned docs -> SQLite (validity dates) -> date filter -> keyword + vector search
-> rank fusion -> local LLM answer with citations

## Run (Python 3.10+)
1. Install Ollama, then: `ollama pull qwen2.5:3b` and `ollama pull nomic-embed-text`
2. `pip install -r requirements.txt`
3. `uvicorn app.main:app --reload`
4. Open http://127.0.0.1:8000/docs and run POST /ingest
5. Open http://127.0.0.1:8000 and ask the same question with different dates
6. `python -m pytest` (no Ollama needed) and `python evaluate.py`

## Make it yours
- Add your own files as `name@YYYY-MM-DD.md` with `## Section` headings, then ingest again
- Tune MIN_SIM using questions that should be refused
- Add PDF input, Docker, and 30+ evaluation questions
