import json
import math
import urllib.request
import urllib.error
from pathlib import Path

OLLAMA_BASE_URL = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "qwen2.5:3b"
BASE_DIR = Path(__file__).resolve().parent
INDEX_PATH = BASE_DIR / "rag_index.json"
SOURCE_EXTENSIONS = {".py", ".md", ".html", ".css", ".txt"}
EXCLUDED_DIRS = {"venv", ".venv", "__pycache__", "uploads"}

def ollama_post(endpoint, payload, timeout=120):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{OLLAMA_BASE_URL}{endpoint}", data=data,
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))

def embed_text(text):
    result = ollama_post("/api/embed", {"model": EMBED_MODEL, "input": text})
    embeddings = result.get("embeddings")
    if not embeddings:
        raise RuntimeError("Ollama tidak mengembalikan embedding. Periksa model embedding.")
    return embeddings[0]

def collect_source_files():
    files = []
    for path in BASE_DIR.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in SOURCE_EXTENSIONS:
            continue
        if any(part in EXCLUDED_DIRS for part in path.parts):
            continue
        if path.name == INDEX_PATH.name:
            continue
        files.append(path)
    return sorted(files)

def split_chunks(text, chunk_size=1100, overlap=160):
    text = text.replace("\r\n", "\n").strip()
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text):
            boundary = text.rfind("\n", start, end)
            if boundary > start + chunk_size // 2:
                end = boundary
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks

def build_index(force=False):
    if INDEX_PATH.exists() and not force:
        try:
            saved = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
            if saved.get("embedding_model") == EMBED_MODEL and saved.get("chunks"):
                return len(saved["chunks"])
        except (OSError, json.JSONDecodeError):
            pass

    records = []
    for file_path in collect_source_files():
        try:
            content = file_path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        relative = str(file_path.relative_to(BASE_DIR))
        for number, chunk in enumerate(split_chunks(content), start=1):
            records.append({"source": relative, "chunk": number, "text": chunk})

    if not records:
        raise RuntimeError("Tidak ada dokumen sumber yang dapat diindeks.")

    for i, record in enumerate(records):
        record["embedding"] = embed_text(record["text"])
    payload = {"embedding_model": EMBED_MODEL, "chunks": records}
    INDEX_PATH.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    return len(records)

def load_index():
    if not INDEX_PATH.exists():
        build_index()
    data = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    if data.get("embedding_model") != EMBED_MODEL:
        raise RuntimeError("Model embedding berubah. Bangun ulang indeks RAG.")
    return data["chunks"]

def cosine_similarity(a, b):
    if len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if not norm_a or not norm_b:
        return 0.0
    return dot / (norm_a * norm_b)

def retrieve(query, top_k=4):
    chunks = load_index()
    query_vector = embed_text(query)
    ranked = []
    for item in chunks:
        score = cosine_similarity(query_vector, item["embedding"])
        ranked.append((score, item))
    ranked.sort(key=lambda pair: pair[0], reverse=True)
    return [
        {"score": round(score, 4), "source": item["source"],
         "chunk": item["chunk"], "text": item["text"]}
        for score, item in ranked[:top_k]
    ]

def answer_question(question):
    results = retrieve(question)
    context = "\n\n".join(
        f"[Sumber: {item['source']} | Bagian: {item['chunk']}]\n{item['text']}"
        for item in results
    )
    prompt = f"""Anda adalah asisten RAG untuk proyek AI Asisten Pengecek Struktur dan Format Laporan Akademik.

Jawab pertanyaan hanya berdasarkan KONTEKS SUMBER di bawah.
- Jangan mengarang fitur, file, fungsi, atau aturan yang tidak tercantum dalam konteks.
- Jika konteks tidak cukup, katakan bahwa informasi tersebut tidak ditemukan dalam sumber proyek.
- Jelaskan dengan Bahasa Indonesia yang jelas dan langsung.
- Sebutkan nama file sumber yang menjadi dasar jawaban.

KONTEKS SUMBER:
{context}

PERTANYAAN:
{question}

JAWABAN:"""
    response = ollama_post("/api/generate", {
        "model": CHAT_MODEL, "prompt": prompt, "stream": False
    }, timeout=180)
    return response.get("response", "Ollama tidak mengembalikan jawaban."), results
