"""Hybrid retrieval (keywords + vectors), filtered by date, merged with rank fusion."""
import difflib, json, math, os, re, sqlite3
from datetime import date

MIN_SIM = float(os.getenv("MIN_SIM", "0.5"))
ALIVE = "valid_from <= :d AND (valid_to IS NULL OR valid_to > :d)"

def cosine(a, b):
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(x * x for x in b))
    return sum(x * y for x, y in zip(a, b)) / norm if norm else 0.0

def retrieve(db_path, question, as_of, embed, k=3):
    db = sqlite3.connect(db_path); db.row_factory = sqlite3.Row
    rows = {r["id"]: dict(r) for r in db.execute(f"SELECT * FROM chunks WHERE {ALIVE}", {"d": as_of})}
    q = embed(question, "query")
    sims = {i: cosine(q, json.loads(r["vec"])) for i, r in rows.items()}
    by_vec = sorted(sims, key=sims.get, reverse=True)
    words = " OR ".join(f'"{w}"' for w in re.findall(r"\w+", question) if len(w) > 2)
    by_kw = [r[0] for r in db.execute("SELECT rowid FROM fts WHERE fts MATCH ? ORDER BY rank", (words,))
             if r[0] in rows] if words else []
    db.close()
    score = {}
    for ranking in (by_vec, by_kw):
        for pos, i in enumerate(ranking):
            score[i] = score.get(i, 0) + 1 / (60 + pos)
    top = sorted(score, key=score.get, reverse=True)[:k]
    return [{**{x: rows[i][x] for x in ("doc", "section", "body", "valid_from", "valid_to")},
             "similarity": round(sims[i], 3)} for i in top]

def answer(db_path, question, as_of, embed, chat):
    as_of = as_of or date.today().isoformat()
    hits = retrieve(db_path, question, as_of, embed)
    refusal = {"answer": "I could not find this in the documents valid on that date.", "as_of": as_of, "sources": []}
    if not hits or max(h["similarity"] for h in hits) < MIN_SIM:
        return refusal
    context = "\n".join(f"[{n}] {h['doc']} / {h['section']}: {h['body']}" for n, h in enumerate(hits, 1))
    reply = chat(f"Answer only from the context, which was valid on {as_of}. Cite like [1]. "
                 f"If the answer is not there, reply NOT_FOUND.\n\n{context}\n\nQuestion: {question}\nAnswer:")
    if "NOT_FOUND" in reply:
        return refusal
    return {"answer": reply, "as_of": as_of, "sources": hits}

def changes(db_path, old, new):
    db = sqlite3.connect(db_path)
    def snap(d):
        return {(a, b): c for a, b, c in db.execute(f"SELECT doc, section, body FROM chunks WHERE {ALIVE}", {"d": d})}
    a, b = snap(old), snap(new)
    db.close()
    return [{"doc": key[0], "section": key[1],
             "diff": list(difflib.ndiff(a.get(key, "").splitlines(), b.get(key, "").splitlines()))}
            for key in sorted(a.keys() | b.keys()) if a.get(key) != b.get(key)]
