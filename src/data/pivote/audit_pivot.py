
import json
import unicodedata
from collections import defaultdict
from pathlib import Path

INPUT = Path("data/processed/cleaned.jsonl")
OUTPUT = Path("data/processed/pivot_audit.txt")

# Guardamos los idiomas asociados a cada texto español.
spanish_groups = defaultdict(lambda: defaultdict(int))

def normalize(text):
    text = unicodedata.normalize("NFC", text)
    return " ".join(text.strip().split())

with INPUT.open("r", encoding="utf-8") as file:
    for line in file:
        record = json.loads(line)

        corpus = record["corpus"]
        lang = record["tgt_lang"]
        spanish = normalize(record["src"])

        if spanish:
            spanish_groups[spanish][lang] += 1

# Contamos las frases españolas que aparecen en varios idiomas.
combinations = {
    ("ko", "ja"): 0,
    ("ko", "hi"): 0,
    ("ja", "hi"): 0,
    ("ko", "ja", "hi"): 0
}

for spanish, languages in spanish_groups.items():
    langs = set(languages.keys())

    if {"ko", "ja"}.issubset(langs):
        combinations[("ko", "ja")] += 1

    if {"ko", "hi"}.issubset(langs):
        combinations[("ko", "hi")] += 1

    if {"ja", "hi"}.issubset(langs):
        combinations[("ja", "hi")] += 1

    if {"ko", "ja", "hi"}.issubset(langs):
        combinations[("ko", "ja", "hi")] += 1

total = len(spanish_groups)

lines = [
    "========== AUDITORÍA DE PIVOTE ==========",
    f"Frases españolas únicas: {total}",
    "",
    "Coincidencias entre idiomas:"
]

for pair, count in combinations.items():
    percentage = count / total * 100 if total else 0
    label = " + ".join(pair)
    lines.append(f"{label}: {count:,} ({percentage:.2f}%)")

lines.append("")
lines.append("Nota: coincidencias calculadas con texto español normalizado.")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text("\n".join(lines), encoding="utf-8")

print("\n".join(lines))
print(f"\nResultado guardado en: {OUTPUT}")
