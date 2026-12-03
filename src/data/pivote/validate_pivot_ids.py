
import json
from collections import Counter

FILE = "data/processed/pivot_pairs.jsonl"

total = 0
missing_ids = 0
invalid_ids = 0
groups = set()
counts = Counter()

with open(FILE, "r", encoding="utf-8") as file:
    for line in file:
        row = json.loads(line)
        total += 1

        pivot_id = row.get("pivot_id")

        if not pivot_id:
            missing_ids += 1
            continue

        if len(pivot_id) != 64:
            invalid_ids += 1

        groups.add(pivot_id)
        counts[(row["src_lang"], row["tgt_lang"])] += 1

print("\n========== VALIDACIÓN DE PIVOT_ID ==========\n")
print("Registros:", f"{total:,}")
print("Grupos únicos:", f"{len(groups):,}")
print("Registros sin ID:", missing_ids)
print("IDs con longitud incorrecta:", invalid_ids)

print("\nRegistros por dirección:")
for direction, count in sorted(counts.items()):
    print(f"{direction[0]} -> {direction[1]}: {count:,}")
