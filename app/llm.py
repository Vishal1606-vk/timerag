import os, requests

URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
CHAT = os.getenv("CHAT_MODEL", "qwen2.5:3b")
EMBED = os.getenv("EMBED_MODEL", "nomic-embed-text")

def embed(text: str, kind: str = "document") -> list[float]:
    r = requests.post(f"{URL}/api/embed", json={"model": EMBED, "input": f"search_{kind}: {text}"}, timeout=120)
    r.raise_for_status()
    return r.json()["embeddings"][0]

def chat(prompt: str) -> str:
    r = requests.post(f"{URL}/api/generate", json={"model": CHAT, "prompt": prompt, "stream": False,
                      "options": {"temperature": 0}}, timeout=300)
    r.raise_for_status()
    return r.json()["response"].strip()
