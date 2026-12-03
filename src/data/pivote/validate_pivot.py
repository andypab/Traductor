
import json
from collections import Counter

FILE = "data/processed/pivot_pairs.jsonl"

allowed = {
    ("ko", "ja"),
    ("ja", "ko"),
    ("ko", "hi"),
    ("hi", "ko"),
    ("ja", "hi"),
    ("hi", "ja")
}

counts = Counter()
seen = set()

errors = Counter()
total = 0

with open(FILE, "r", encoding="utf-8") as file:
    for line_number, line in enumerate(file, start=1):
        total += 1

        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            errors["json_invalido"] += 1
            continue

        required = {
            "src", "tgt", "src_lang", "tgt_lang", "corpus"
        }

        if not required.issubset(row):
            errors["campos_faltantes"] += 1
            continue

        if not row["src"].strip() or not row["tgt"].strip():
            errors["textos_vacios"] += 1

        if (row["src_lang"], row["tgt_lang"]) not in allowed:
            errors["direccion_invalida"] += 1

        if row["corpus"] != "TED2020_pivot":
            errors["corpus_incorrecto"] += 1

        key = (
            row["src"],
            row["tgt"],
            row["src_lang"],
            row["tgt_lang"]
        )

        if key in seen:
            errors["duplicados"] += 1
        else:
            seen.add(key)

        counts[(row["src_lang"], row["tgt_lang"])] += 1

print("\n========== VALIDACIÓN DEL PIVOTE ==========\n")
print("Total de registros:", f"{total:,}")

print("\nRegistros por dirección:")
for direction in sorted(allowed):
    print(
        f"{direction[0]} -> {direction[1]}:",
        f"{counts[direction]:,}"
    )

print("\nErrores detectados:")
if errors:
    for error, count in errors.items():
        print(f"{error}: {count}")
else:
    print("Ninguno")

print("\nRegistros únicos:", f"{len(seen):,}")
