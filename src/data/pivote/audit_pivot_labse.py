
import json
import csv
import random
import numpy as np

from pathlib import Path
from collections import defaultdict, Counter
from statistics import mean, median
from sentence_transformers import SentenceTransformer

# Configuración
INPUT = Path("data/processed/pivot_pairs.jsonl")
OUTPUT = Path("data/processed/pivot_labse_audit.csv")

SAMPLE_SIZE = 200
SEED = 42
MODEL_NAME = "sentence-transformers/LaBSE"

# Direcciones sintéticas esperadas
EXPECTED_DIRECTIONS = {
    ("ko", "ja"),
    ("ja", "ko"),
    ("ko", "hi"),
    ("hi", "ko"),
    ("ja", "hi"),
    ("hi", "ja"),
}

rng = random.Random(SEED)

# Muestreo aleatorio por dirección mediante reservoir sampling
samples = defaultdict(list)
counts = Counter()

print("Leyendo pares sintéticos y seleccionando muestras...")

with INPUT.open("r", encoding="utf-8") as file:
    for line in file:
        row = json.loads(line)

        direction = (row["src_lang"], row["tgt_lang"])

        if direction not in EXPECTED_DIRECTIONS:
            continue

        counts[direction] += 1
        current_count = counts[direction]

        if len(samples[direction]) < SAMPLE_SIZE:
            samples[direction].append(row)
        else:
            position = rng.randrange(current_count)

            if position < SAMPLE_SIZE:
                samples[direction][position] = row

# Comprobar que todas las direcciones tengan suficientes registros
for direction in sorted(EXPECTED_DIRECTIONS):
    available = counts[direction]

    if available < SAMPLE_SIZE:
        raise ValueError(
            f"Solo hay {available} registros para "
            f"{direction[0]} -> {direction[1]}"
        )

    print(
        f"{direction[0]} -> {direction[1]}: "
        f"{available:,} disponibles; "
        f"{len(samples[direction])} seleccionados"
    )

# Organizar las 1,200 muestras
selected_rows = []

for direction in sorted(EXPECTED_DIRECTIONS):
    selected_rows.extend(samples[direction])

print("\nTotal de pares seleccionados:", len(selected_rows))

# Cargar LaBSE
print("\nCargando modelo LaBSE...")
model = SentenceTransformer(MODEL_NAME)

source_texts = [row["src"] for row in selected_rows]
target_texts = [row["tgt"] for row in selected_rows]

# Generar embeddings normalizados
print("\nCalculando embeddings del idioma origen...")

source_embeddings = model.encode(
    source_texts,
    batch_size=32,
    show_progress_bar=True,
    normalize_embeddings=True
)

print("\nCalculando embeddings del idioma destino...")

target_embeddings = model.encode(
    target_texts,
    batch_size=32,
    show_progress_bar=True,
    normalize_embeddings=True
)

# Similitud coseno
similarities = np.sum(
    source_embeddings * target_embeddings,
    axis=1
)

# Guardar resultados
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

results = []

for row, similarity in zip(selected_rows, similarities):
    results.append({
        "corpus": row["corpus"],
        "src_lang": row["src_lang"],
        "tgt_lang": row["tgt_lang"],
        "similarity": round(float(similarity), 4),
        "src": row["src"],
        "tgt": row["tgt"],
        "pivot_id": row.get("pivot_id", "")
    })

fieldnames = [
    "corpus",
    "src_lang",
    "tgt_lang",
    "similarity",
    "src",
    "tgt",
    "pivot_id"
]

with OUTPUT.open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(results)

# Resumen por dirección
print("\n========== RESULTADOS AUDITORÍA LABSE PIVOTE ==========")

for direction in sorted(EXPECTED_DIRECTIONS):
    scores = [
        row["similarity"]
        for row in results
        if (row["src_lang"], row["tgt_lang"]) == direction
    ]

    print(f"\n{direction[0]} -> {direction[1]}")
    print("Muestra:", len(scores))
    print("Promedio:", round(mean(scores), 4))
    print("Mediana:", round(median(scores), 4))
    print("Mínimo:", round(min(scores), 4))

print("\n========== ARCHIVO GENERADO ==========")
print(OUTPUT)
