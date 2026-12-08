import re

# Master Structure v1.1
REQUIRED = {
    1: {"title": "Pendahuluan", "subsections": ["1.1", "1.2", "1.3", "1.4", "1.5"]},
    2: {"title": "Landasan Teori", "subsections": ["2.1"]},
    3: {"title": "Analisa dan Perancangan", "subsections": ["3.1", "3.2"]},
    4: {"title": "Implementasi Perangkat Lunak", "subsections": ["4.1", "4.2"]},
    5: {"title": "Kesimpulan dan Saran", "subsections": ["5.1", "5.2"]},
}

ROMAN_TO_INT = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5,
                "1": 1, "2": 2, "3": 3, "4": 4, "5": 5}

def normalize_lines(text):
    return [re.sub(r"\s+", " ", line).strip() for line in text.splitlines() if line.strip()]

def find_chapters(lines):
    found = []
    # Mendukung BAB I, BAB 1, dan variasi spasi/tanda baca.
    pattern = re.compile(r"^\s*BAB\s+(I{1,3}|IV|V|[1-5])(?:\s*[\.\:\-]?\s*)(.*)$", re.I)
    for index, line in enumerate(lines):
        match = pattern.match(line)
        if match:
            numeral = match.group(1).upper()
            number = ROMAN_TO_INT.get(numeral)
            if number:
                found.append({"number": number, "line": line, "index": index})
    # Hilangkan duplikasi nomor BAB yang terdeteksi berulang; simpan kemunculan pertama.
    unique = {}
    for item in found:
        unique.setdefault(item["number"], item)
    return sorted(unique.values(), key=lambda x: x["index"])

def find_subsections(lines):
    found = []
    pattern = re.compile(r"^\s*(\d+(?:\.\d+){1,3})\s*[\.\)]?\s+(.+)$")
    for index, line in enumerate(lines):
        match = pattern.match(line)
        if match:
            number = match.group(1)
            found.append({"number": number, "line": line, "index": index})
    return found

def check_structure(text):
    lines = normalize_lines(text)
    chapters = find_chapters(lines)
    subsections = find_subsections(lines)
    issues = []

    chapter_numbers = [item["number"] for item in chapters]
    for number in range(1, 6):
        if number not in chapter_numbers:
            issues.append(f"BAB {number} belum ditemukan.")

    if chapter_numbers != sorted(chapter_numbers):
        issues.append("Urutan BAB tidak sesuai (BAB I sampai BAB V).")

    # Periksa subbab wajib berdasarkan nomor subbab.
    subsection_numbers = [item["number"] for item in subsections]
    for chapter, data in REQUIRED.items():
        for required_number in data["subsections"]:
            if required_number not in subsection_numbers:
                issues.append(f"Subbab {required_number} belum ditemukan.")

    # Periksa urutan penomoran subbab dalam dokumen.
    positions = {item["number"]: item["index"] for item in subsections}
    present_required = [
        number for chapter in REQUIRED.values()
        for number in chapter["subsections"] if number in positions
    ]
    actual_order = sorted(present_required, key=lambda number: positions[number])
    expected_order = sorted(present_required, key=lambda number: tuple(map(int, number.split("."))))
    if actual_order != expected_order:
        issues.append("Urutan penomoran subbab tidak konsisten.")

    # Periksa apakah subbab ditempatkan setelah BAB induknya dan sebelum BAB berikutnya.
    chapter_positions = {item["number"]: item["index"] for item in chapters}
    for item in subsections:
        parts = item["number"].split(".")
        parent = int(parts[0])
        if parent not in chapter_positions:
            issues.append(f"Subbab {item['number']} ditemukan tanpa BAB {parent} yang terdeteksi.")
            continue
        next_chapter_position = chapter_positions.get(parent + 1)
        if item["index"] < chapter_positions[parent]:
            issues.append(f"Subbab {item['number']} muncul sebelum BAB {parent}.")
        elif next_chapter_position is not None and item["index"] > next_chapter_position:
            issues.append(f"Subbab {item['number']} berada setelah BAB {parent + 1}; periksa hierarkinya.")

    # Deteksi lompatan tingkat: 1.1.1 tanpa 1.1; 1.1.1.1 tanpa 1.1.1.
    for item in subsections:
        parts = item["number"].split(".")
        if len(parts) >= 3:
            parent = ".".join(parts[:-1])
            if parent not in subsection_numbers:
                issues.append(f"Hierarki {item['number']} tidak memiliki induk {parent}.")

    # Hilangkan pesan yang sama agar hasil ringkas.
    issues = list(dict.fromkeys(issues))
    return {
        "total_chapters": len(chapters),
        "chapters_found": [f"BAB {x['number']}" for x in chapters],
        "subsections_found": [x["number"] for x in subsections],
        "issues": issues,
        "status": "LULUS" if not issues else "PERLU PERBAIKAN",
        "checked_items": [
            "Kelengkapan BAB I–V",
            "Urutan BAB",
            "Kelengkapan subbab wajib",
            "Urutan penomoran subbab",
            "Konsistensi hierarki BAB dan subbab",
        ],
    }
