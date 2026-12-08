from flask import Flask, render_template, request
from pathlib import Path
from werkzeug.utils import secure_filename
from docx import Document
import os
from checker import check_structure
from ollama_client import explain_result

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024
app.config["UPLOAD_FOLDER"] = "uploads"
ALLOWED_EXTENSIONS = {"docx", "txt"}
Path(app.config["UPLOAD_FOLDER"]).mkdir(exist_ok=True)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def read_document(path):
    ext = path.rsplit(".", 1)[1].lower()
    if ext == "txt":
        with open(path, "r", encoding="utf-8-sig") as f:
            return f.read()
    if ext == "docx":
        doc = Document(path)
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    raise ValueError("Format dokumen tidak didukung.")

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/baca-dokumen", methods=["POST"])
def baca_dokumen():
    file = request.files.get("dokumen")
    if not file or file.filename == "":
        return render_template("index.html", error="Pilih dokumen terlebih dahulu.")
    if not allowed_file(file.filename):
        return render_template("index.html", error="Format yang didukung hanya DOCX dan TXT.")

    filename = secure_filename(file.filename)
    saved_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(saved_path)

    try:
        text = read_document(saved_path)
        if not text.strip():
            raise ValueError("Dokumen tidak memiliki teks yang dapat dibaca.")
        result = check_structure(text)
        result["ai_explanation"] = explain_result(result)
        result["filename"] = filename
        return render_template("result.html", result=result)
    except Exception as exc:
        return render_template("index.html", error=f"Gagal memproses dokumen: {exc}")
    finally:
        try:
            os.remove(saved_path)
        except OSError:
            pass

@app.errorhandler(413)
def too_large(_error):
    return render_template("index.html", error="Ukuran file maksimal 10 MB."), 413

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
