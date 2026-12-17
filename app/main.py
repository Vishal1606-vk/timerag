from datetime import date
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from . import llm, rag, store

DB = "timerag.db"
app = FastAPI(title="TimeRAG")

@app.post("/ingest")
def ingest():
    return {"chunks": store.ingest(DB, "docs", llm.embed)}

@app.get("/ask")
def ask(q: str, as_of: date | None = None):
    return rag.answer(DB, q, as_of.isoformat() if as_of else None, llm.embed, llm.chat)

@app.get("/changes")
def changes(old: date, new: date):
    return rag.changes(DB, old.isoformat(), new.isoformat())

@app.get("/", response_class=HTMLResponse)
def home():
    return """<meta name=viewport content="width=device-width"><h2>TimeRAG</h2>
<input id=q size=40 placeholder="How many casual leaves do I get?"> <input id=d type=date>
<button onclick="go()">Ask</button><pre id=o style="white-space:pre-wrap"></pre>
<script>async function go(){o.textContent='Thinking...';
let u='/ask?q='+encodeURIComponent(q.value)+(d.value?'&as_of='+d.value:'');
try{let r=await(await fetch(u)).json();o.textContent=r.answer+'\\n\\n'+r.sources.map((s,i)=>'['+(i+1)+'] '+s.doc+' / '+s.section+' (from '+s.valid_from+')').join('\\n')}
catch(e){o.textContent='Error. Is Ollama running, and did you call /ingest?'}}</script>"""
