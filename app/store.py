"""SQLite store: every section remembers the dates during which it was true."""
import json, re, sqlite3
from pathlib import Path

def sections(text):
    for block in re.split(r"(?m)^## ", text)[1:]:
        title, _, body = block.partition("\n")
        yield title.strip(), body.strip()

def ingest(db_path, docs_dir, embed):
    db = sqlite3.connect(db_path)
    db.executescript("""
    DROP TABLE IF EXISTS chunks; DROP TABLE IF EXISTS fts;
    CREATE TABLE chunks(id INTEGER PRIMARY KEY, doc TEXT, section TEXT, body TEXT,
                        valid_from TEXT, valid_to TEXT, vec TEXT);
    CREATE VIRTUAL TABLE fts USING fts5(text);""")
    versions = {}
    for f in Path(docs_dir).glob("*@*.md"):          # name@YYYY-MM-DD.md
        doc, date = f.stem.split("@")
        versions.setdefault(doc, []).append((date, f))
    for doc, files in versions.items():
        files.sort()
        for i, (start, f) in enumerate(files):
            end = files[i + 1][0] if i + 1 < len(files) else None
            for title, body in sections(f.read_text(encoding="utf-8")):
                text = f"{doc} {title}. {body}"
                cur = db.execute("INSERT INTO chunks VALUES(NULL,?,?,?,?,?,?)",
                                 (doc, title, body, start, end, json.dumps(embed(text))))
                db.execute("INSERT INTO fts(rowid, text) VALUES(?,?)", (cur.lastrowid, text))
    db.commit()
    count = db.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
    db.close()
    return count
