import json
import urllib.request
import urllib.error

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:3b"

def explain_result(result):
    """Meminta Ollama menjelaskan hasil pemeriksaan deterministik."""
    prompt = (
        "Anda adalah asisten pemeriksa struktur laporan akademik. "
        "Jelaskan hasil pemeriksaan berikut dalam Bahasa Indonesia yang ringkas. "
        "Jangan mengubah status atau menambah temuan yang tidak ada. "
        "Jika tidak ada masalah, berikan apresiasi singkat.\\n\\n"
        + json.dumps(result, ensure_ascii=False, indent=2)
    )
    payload = json.dumps({
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False
    }).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_URL, data=payload,
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as response:
            data = json.loads(response.read().decode("utf-8"))
            return data.get("response", "Ollama tidak mengembalikan penjelasan.")
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return (
            "Penjelasan AI belum tersedia karena Ollama tidak dapat dihubungi. "
            "Hasil pemeriksaan struktur tetap ditampilkan. "
            f"Detail: {exc}"
        )
