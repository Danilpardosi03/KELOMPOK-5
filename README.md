# AI Asisten Pengecek Struktur dan Format Laporan Akademik

## Teknologi
- Python
- Flask
- python-docx
- Ollama (model default: `qwen2.5:3b`)

## Struktur pemeriksaan
1. Kelengkapan BAB I–V
2. Urutan BAB
3. Kelengkapan subbab wajib
4. Urutan penomoran subbab
5. Konsistensi hierarki BAB dan subbab

Pemeriksaan struktur dilakukan oleh `checker.py`. Ollama digunakan untuk memberikan penjelasan atas hasil pemeriksaan, bukan menentukan ulang status pemeriksaan.

## Instalasi di Windows

Buka PowerShell pada folder proyek, lalu jalankan:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

Jika PowerShell memblokir aktivasi, jalankan perintah ini untuk sesi terminal saat ini:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## Menyiapkan Ollama

Pastikan Ollama sudah terpasang dan berjalan. Unduh model:

```powershell
ollama pull qwen2.5:3b
```

Pastikan layanan Ollama tersedia di `http://localhost:11434`.

## Menjalankan aplikasi

```powershell
py app.py
```

Buka browser pada:

`http://127.0.0.1:5000`

## Pengujian tanpa Ollama
Aplikasi tetap menjalankan pemeriksaan struktur meskipun Ollama tidak aktif. Bagian penjelasan AI akan menampilkan informasi bahwa Ollama belum dapat dihubungi.

## Catatan
- Format yang diterima: DOCX dan TXT.
- Batas ukuran unggahan: 10 MB.
- Dokumen unggahan dihapus dari folder `uploads` setelah diproses.
- Pemeriksaan judul BAB mengandalkan pola penulisan seperti `BAB I Pendahuluan` atau `BAB 1 Pendahuluan`.
- Ini merupakan prototipe awal. Hasil perlu diuji dengan variasi format dokumen sebelum digunakan sebagai pemeriksa final.
