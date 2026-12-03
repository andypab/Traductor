
import json
import hashlib
import unicodedata
from collections import Counter
from pathlib import Path

ORIGINAL = Path("data/processed/cleaned.jsonl")
PIVOT = Path("data/processed/pivot_pairs.jsonl")
OUTPUT = Path("data/processed/multilingual_pre_split.jsonl")

EXCLUDED_CORPORA = {"WikiMatrix"}

def normalize(text):
    text = unicodedata.normalize("NFC", text)
    return " ".join(text.strip().split())

def make_pivot_id(spanish):
    return hashlib.sha256(
        spanish.encode("utf-8")
    ).hexdigest()

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

counts = Counter()
total = 0

with OUTPUT.open("w", encoding="utf-8") as out:

    # 1. Incorporar los datos originales y sus direcciones inversas.
    with ORIGINAL.open("r", encoding="utf-8") as file:

        for line in file:
            row = json.loads(line)

            if row["corpus"] in EXCLUDED_CORPORA:
                continue

            spanish = normalize(row["src"])
            pivot_id = make_pivot_id(spanish)

            forward = {
                "src": row["src"],
                "tgt": row["tgt"],
                "src_lang": row["src_lang"],
                "tgt_lang": row["tgt_lang"],
                "corpus": row["corpus"],
                "pivot_id": pivot_id
            }

            reverse = {
                "src": row["tgt"],
                "tgt": row["src"],
                "src_lang": row["tgt_lang"],
                "tgt_lang": row["src_lang"],
                "corpus": row["corpus"],
                "pivot_id": pivot_id
            }

            for record in (forward, reverse):
                out.write(
                    json.dumps(record, ensure_ascii=False) + "\n"
                )

                counts[
                    (record["src_lang"], record["tgt_lang"])
                ] += 1

                total += 1

    # 2. Incorporar los pares sintéticos entre idiomas asiáticos.
    with PIVOT.open("r", encoding="utf-8") as file:

        for line in file:
            row = json.loads(line)

            out.write(
                json.dumps(row, ensure_ascii=False) + "\n"
            )

            counts[
                (row["src_lang"], row["tgt_lang"])
            ] += 1

            total += 1

print("\n========== DATASET MULTILINGÜE ==========\n")

print("Total de registros:", f"{total:,}")

print("\nRegistros por dirección:")

for direction, count in sorted(counts.items()):
    print(
        f"{direction[0]} -> {direction[1]}:",
        f"{count:,}"
    )

print("\nArchivo generado:", OUTPUT)
