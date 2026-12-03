
import json
import unicodedata
from collections import defaultdict
from pathlib import Path

INPUT = Path("data/processed/cleaned.jsonl")

def normalize(text):
    text = unicodedata.normalize("NFC", text)
    return " ".join(text.strip().split())

# Frase española -> cantidad de registros por idioma
groups = defaultdict(lambda: defaultdict(int))

records = 0

with INPUT.open("r", encoding="utf-8") as file:
    for line in file:
        row = json.loads(line)

        if row["corpus"] != "TED2020":
            continue

        lang = row["tgt_lang"]

        if lang not in ("ko", "ja", "hi"):
            continue

        spanish = normalize(row["src"])

        if spanish:
            groups[spanish][lang] += 1
            records += 1

# Conjuntos de frases por idioma
by_lang = {
    lang: {
        phrase for phrase, counts in groups.items()
        if counts[lang] > 0
    }
    for lang in ("ko", "ja", "hi")
}

ko = by_lang["ko"]
ja = by_lang["ja"]
hi = by_lang["hi"]

print("\n========== AUDITORÍA TED2020 ==========\n")

print("Registros analizados:", records)

for lang in ("ko", "ja", "hi"):
    repeated = sum(
        1 for phrase in by_lang[lang]
        if groups[phrase][lang] > 1
    )

    print(f"\nIdioma {lang}:")
    print("Frases españolas únicas:", len(by_lang[lang]))
    print("Frases con varias traducciones:", repeated)

print("\n========== COINCIDENCIAS ==========\n")

print("Coreano + Japonés:", len(ko & ja))
print("Coreano + Hindi:", len(ko & hi))
print("Japonés + Hindi:", len(ja & hi))
print("Los tres idiomas:", len(ko & ja & hi))

print("\n========== MULTIPLICIDAD ==========\n")

triple = ko & ja & hi

print(
    "Frases triples con múltiples traducciones en algún idioma:",
    sum(
        1 for phrase in triple
        if any(groups[phrase][lang] > 1 for lang in ("ko", "ja", "hi"))
    )
)

print("\nAuditoría terminada.")
