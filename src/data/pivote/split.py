
import json
import hashlib
from collections import Counter
from pathlib import Path

INPUT = Path("data/processed/multilingual_pre_split.jsonl")
OUTPUT_DIR = Path("data/processed")

# La asignación será reproducible.
SPLIT_SEED = "rol1-datos-split-v1"

counts = Counter()
directions = {
    "train": Counter(),
    "val": Counter(),
    "test": Counter()
}

groups = {
    "train": set(),
    "val": set(),
    "test": set()
}

def assign_split(pivot_id):
    value = hashlib.sha256(
        f"{SPLIT_SEED}:{pivot_id}".encode("utf-8")
    ).hexdigest()

    number = int(value[:8], 16) / 0xFFFFFFFF

    if number < 0.98:
        return "train"
    elif number < 0.99:
        return "val"
    else:
        return "test"

# Abrir los tres archivos de salida.
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

files = {
    name: open(
        OUTPUT_DIR / f"{name}.jsonl",
        "w",
        encoding="utf-8"
    )
    for name in ("train", "val", "test")
}

try:
    with INPUT.open("r", encoding="utf-8") as source:

        for line in source:
            row = json.loads(line)

            pivot_id = row["pivot_id"]
            split = assign_split(pivot_id)

            files[split].write(
                json.dumps(row, ensure_ascii=False) + "\n"
            )

            counts[split] += 1

            directions[split][
                (row["src_lang"], row["tgt_lang"])
            ] += 1

            groups[split].add(pivot_id)

finally:
    for file in files.values():
        file.close()

print("\n========== DIVISIÓN DEL DATASET ==========\n")

total = sum(counts.values())

for split in ("train", "val", "test"):
    percentage = counts[split] / total * 100

    print(f"\n{split.upper()}")
    print("Registros:", f"{counts[split]:,}")
    print("Porcentaje:", f"{percentage:.2f}%")
    print("Grupos de pivote:", f"{len(groups[split]):,}")

    print("Direcciones:")
    for direction, count in sorted(directions[split].items()):
        print(
            f"  {direction[0]} -> {direction[1]}:",
            f"{count:,}"
        )

print("\n========== TOTAL ==========")
print("Registros:", f"{total:,}")

print("\nArchivos generados:")
print("data/processed/train.jsonl")
print("data/processed/val.jsonl")
print("data/processed/test.jsonl")
