from app import rag, store

def fake_embed(text, kind="document"):
    return [float(text.lower().count(w)) for w in ("leave", "home", "laptop")] + [0.1]

def build(tmp_path):
    db = str(tmp_path / "t.db")
    assert store.ingest(db, "docs", fake_embed) == 6
    return db

def test_date_picks_version(tmp_path):
    db = build(tmp_path)
    for d, n in (("2025-06-01", "8"), ("2026-04-01", "12")):
        top = rag.retrieve(db, "casual leave", d, fake_embed)[0]
        assert f"{n} casual" in top["body"]

def test_refuses_before_any_policy(tmp_path):
    out = rag.answer(build(tmp_path), "casual leave", "2020-01-01", fake_embed, lambda p: "x")
    assert out["sources"] == []

def test_changes(tmp_path):
    diff = rag.changes(build(tmp_path), "2025-06-01", "2026-06-01")
    assert [c["section"] for c in diff] == ["Casual leave", "Work from home"]
