
import json
from pathlib import Path
from collections import Counter

DATA_DIR = Path("data/processed")
SPLITS = ("train", "val", "test")

pivot_ids = {}
directions = {}
totals = {}

for split in SPLITS:
    path = DATA_DIR / f"{split}.jsonl"

    ids = set()
    direction_counts = Counter()
    total = 0
    missing_ids = 0

    with path.open("r", encoding="utf-8") as file:
        for line in file:
            row = json.loads(line)
            total += 1

            pivot_id = row.get("pivot_id")

            if not pivot_id:
                missing_ids += 1
            else:
                ids.add(pivot_id)

            direction = (
                row["src_lang"],
                row["tgt_lang"]
            )
            direction_counts[direction] += 1

    pivot_ids[split] = ids
    directions[split] = direction_counts
    totals[split] = total

    print(f"\n{split.upper()}")
    print("Registros:", f"{total:,}")
    print("Grupos de pivote:", f"{len(ids):,}")
    print("Registros sin pivot_id:", missing_ids)
    print("Direcciones:", len(direction_counts))

print("\n========== AUDITORÍA DE DATA LEAKAGE ==========")

pairs = [
    ("train", "val"),
    ("train", "test"),
    ("val", "test")
]

total_overlap = 0

for first, second in pairs:
    overlap = pivot_ids[first] & pivot_ids[second]
    total_overlap += len(overlap)

    print(f"\n{first.upper()} vs {second.upper()}")
    print("pivot_id compartidos:", len(overlap))

print("\n========== DIRECCIONES ==========")

expected_directions = {
    (src, tgt)
    for src in ("es", "hi", "ja", "ko")
    for tgt in ("es", "hi", "ja", "ko")
    if src != tgt
}

for split in SPLITS:
    missing = expected_directions - set(directions[split])

    print(f"\n{split.upper()}")
    print("Direcciones presentes:", len(directions[split]))
    print("Direcciones faltantes:", len(missing))

    if missing:
        print("Detalle:", sorted(missing))

print("\n========== RESULTADO FINAL ==========")

if total_overlap == 0:
    print("CORRECTO: no hay pivot_id compartidos entre particiones.")
else:
    print("ADVERTENCIA: se detectaron pivot_id compartidos.")

if all(
    set(directions[split]) == expected_directions
    for split in SPLITS
):
    print("CORRECTO: las 12 direcciones están en las tres particiones.")
else:
    print("ADVERTENCIA: faltan direcciones en alguna partición.")
