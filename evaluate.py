"""Run after ingesting. Checks that retrieval picks the right version."""
from app import llm, rag
CASES = [("How many casual leaves do I get?", "2025-06-01", "8 casual"),
         ("How many casual leaves do I get?", "2026-06-01", "12 casual"),
         ("How often can I work from home?", "2025-06-01", "1 day"),
         ("How often can I work from home?", "2026-06-01", "2 days"),
         ("When do I get a new computer?", "2026-06-01", "4 years")]
hits = 0
for q, d, expected in CASES:
    top = rag.retrieve("timerag.db", q, d, llm.embed, k=1)
    ok = bool(top) and expected in top[0]["body"]
    hits += ok
    print("PASS" if ok else "FAIL", d, q)
print(f"hit@1: {hits}/{len(CASES)}")
