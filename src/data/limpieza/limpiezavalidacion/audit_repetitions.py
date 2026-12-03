
import json
import re
import csv
from collections import defaultdict

INPUT_FILE = "data/processed/cleaned.jsonl"
OUTPUT_FILE = "data/processed/audit_repetitions.csv"

def find_repetition(text):
    text = re.sub(r"\s+", " ", text).strip()
    match = re.search(r"(.{20,}?)\1", text)

    if match:
        return match.group(1).strip()

    return ""

results = []
summary = defaultdict(lambda: {
    "total": 0,
    "ambos": 0,
    "solo_destino": 0,
    "solo_origen": 0
})

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    for line in file:
        record = json.loads(line)

        src_repeat = find_repetition(record["src"])
        tgt_repeat = find_repetition(record["tgt"])

        if not src_repeat and not tgt_repeat:
            continue

        corpus = record["corpus"]
        summary[corpus]["total"] += 1

        if src_repeat and tgt_repeat:
            category = "ambos"
            summary[corpus]["ambos"] += 1
        elif tgt_repeat:
            category = "solo_destino"
            summary[corpus]["solo_destino"] += 1
        else:
            category = "solo_origen"
            summary[corpus]["solo_origen"] += 1

        results.append({
            "corpus": corpus,
            "categoria": category,
            "repeticion_origen": src_repeat,
            "repeticion_destino": tgt_repeat,
            "src": record["src"],
            "tgt": record["tgt"]
        })

with open(OUTPUT_FILE, "w", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print("\n========== CLASIFICACIÓN DE REPETICIONES ==========")

for corpus, data in summary.items():
    print(f"\n{corpus}")
    print(f"Total de registros con repeticiones: {data['total']:,}")
    print(f"En ambos idiomas: {data['ambos']:,}")
    print(f"Solo en destino: {data['solo_destino']:,}")
    print(f"Solo en origen: {data['solo_origen']:,}")

print(f"\nArchivo generado: {OUTPUT_FILE}")
