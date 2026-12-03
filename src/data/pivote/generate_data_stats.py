import json
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT / "data" / "processed"
OUTPUT = ROOT / "data" / "DATA_STATS.md"

SPLITS = ["train", "val", "test"]
stats = defaultdict(lambda: {
    "count": 0,
    "src_words": 0,
    "tgt_words": 0,
    "examples": []
})

total_records = 0

for split in SPLITS:
    path = DATA_DIR / f"{split}.jsonl"

    if not path.exists():
        raise FileNotFoundError(f"No se encontró: {path}")

    with path.open("r", encoding="utf-8") as file:
        for line in file:
            record = json.loads(line)

            src = record["src"]
            tgt = record["tgt"]
            direction = f'{record["src_lang"]} → {record["tgt_lang"]}'

            item = stats[direction]
            item["count"] += 1
            item["src_words"] += len(src.split())
            item["tgt_words"] += len(tgt.split())
            total_records += 1

            if len(item["examples"]) < 10:
                item["examples"].append({
                    "src": src,
                    "tgt": tgt,
                    "corpus": record["corpus"]
                })

    print(f"Procesado: {split}.jsonl")

lines = [
    "# Estadísticas del dataset multilingüe",
    "",
    f"Total de registros analizados: **{total_records:,}**",
    "",
    "Las longitudes promedio se estiman contando segmentos separados por espacios. En japonés y coreano, esta medida no equivale necesariamente al número de palabras lingüísticas.",
    "",
    "## Distribución por dirección y partición",
    "",
    "| Dirección | Train | Val | Test | Total |",
    "|---|---:|---:|---:|---:|"
]

split_counts = defaultdict(lambda: defaultdict(int))

# Segunda lectura para obtener los conteos por partición.
for split in SPLITS:
    path = DATA_DIR / f"{split}.jsonl"

    with path.open("r", encoding="utf-8") as file:
        for line in file:
            record = json.loads(line)
            direction = f'{record["src_lang"]} → {record["tgt_lang"]}'
            split_counts[direction][split] += 1

for direction in sorted(stats):
    train = split_counts[direction]["train"]
    val = split_counts[direction]["val"]
    test = split_counts[direction]["test"]
    total = stats[direction]["count"]

    lines.append(
        f"| {direction} | {train:,} | {val:,} | {test:,} | {total:,} |"
    )

lines.extend([
    "",
    "## Longitud promedio por dirección",
    "",
    "| Dirección | Promedio origen (segmentos separados por espacios) | Promedio destino (segmentos separados por espacios) |",
    "|---|---:|---:|"
])

for direction in sorted(stats):
    item = stats[direction]
    count = item["count"]

    avg_src = item["src_words"] / count
    avg_tgt = item["tgt_words"] / count

    lines.append(
        f"| {direction} | {avg_src:.2f} | {avg_tgt:.2f} |"
    )

lines.extend(["", "## Ejemplos de traducción", ""])

for direction in sorted(stats):
    lines.extend([f"### {direction}", ""])

    for i, example in enumerate(stats[direction]["examples"], 1):
        lines.extend([
            f"**Ejemplo {i} — {example['corpus']}**",
            "",
            f"- Origen: {example['src']}",
            f"- Traducción: {example['tgt']}",
            ""
        ])

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text("\n".join(lines), encoding="utf-8")

print("\nEstadísticas generadas correctamente.")
print(f"Total de registros: {total_records:,}")
print(f"Direcciones encontradas: {len(stats)}")
print(f"Archivo: {OUTPUT}")
