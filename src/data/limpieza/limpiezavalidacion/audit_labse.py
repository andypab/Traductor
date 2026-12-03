
import json
import csv
import random
import numpy as np

from collections import defaultdict
from sentence_transformers import SentenceTransformer

INPUT_FILE = "data/processed/cleaned.jsonl"
OUTPUT_FILE = "data/processed/audit_labse.csv"

SAMPLE_SIZE = 200
SEED = 42

random.seed(SEED)

# Muestreo aleatorio reproducible por corpus e idioma destino.
samples = defaultdict(list)
counts = defaultdict(int)

print("Leyendo datos y seleccionando muestras...")

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    for line in file:
        record = json.loads(line)

        key = (record["corpus"], record["tgt_lang"])
        counts[key] += 1

        current = samples[key]

        if len(current) < SAMPLE_SIZE:
            current.append(record)
        else:
            index = random.randint(0, counts[key] - 1)

            if index < SAMPLE_SIZE:
                current[index] = record

# Organizar las muestras.
groups = []

for key, records in samples.items():
    for record in records:
        groups.append({
            "corpus": record["corpus"],
            "tgt_lang": record["tgt_lang"],
            "src": record["src"],
            "tgt": record["tgt"]
        })

print(f"Total de pares seleccionados: {len(groups)}")

# Cargar LaBSE.
print("\nCargando modelo LaBSE...")
model = SentenceTransformer("sentence-transformers/LaBSE")

# Obtener embeddings normalizados.
print("Calculando similitudes semánticas...")

src_texts = [item["src"] for item in groups]
tgt_texts = [item["tgt"] for item in groups]

src_embeddings = model.encode(
    src_texts,
    normalize_embeddings=True,
    show_progress_bar=True
)

tgt_embeddings = model.encode(
    tgt_texts,
    normalize_embeddings=True,
    show_progress_bar=True
)

# Producto punto = similitud coseno porque están normalizados.
scores = np.sum(src_embeddings * tgt_embeddings, axis=1)

for item, score in zip(groups, scores):
    item["similarity"] = float(score)

# Resultados por corpus e idioma.
print("\n========== RESULTADOS LABSE ==========")

keys = sorted(samples.keys())

for key in keys:
    corpus, language = key

    results = [
        item for item in groups
        if item["corpus"] == corpus
        and item["tgt_lang"] == language
    ]

    values = [item["similarity"] for item in results]

    print(f"\n{corpus} | es-{language}")
    print(f"Registros originales: {counts[key]:,}")
    print(f"Muestra analizada: {len(results)}")
    print(f"Promedio: {np.mean(values):.4f}")
    print(f"Mediana: {np.median(values):.4f}")
    print(f"Mínimo: {np.min(values):.4f}")

    print("\nCinco pares con menor similitud:")

    for item in sorted(results, key=lambda x: x["similarity"])[:5]:
        print(f"\nSimilitud: {item['similarity']:.4f}")
        print("ES:", item["src"][:300])
        print("Destino:", item["tgt"][:300])

# Guardar todos los resultados de la muestra.
fields = [
    "corpus",
    "tgt_lang",
    "similarity",
    "src",
    "tgt"
]

with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8-sig",
    newline=""
) as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(
        sorted(groups, key=lambda x: x["similarity"])
    )

print(f"\nArchivo generado: {OUTPUT_FILE}")
print("========== FIN DE AUDITORÍA ==========")
