
from pathlib import Path
from collections import Counter, defaultdict
import json
import random

ROOT = Path(__file__).resolve().parents[4]
INPUT_FILE = ROOT / "data" / "processed" / "cleaned.jsonl"

EXPECTED_LANGUAGES = {
    "TED2020": {"ko", "ja", "hi"},
    "QED": {"hi"},
    "Tatoeba": {"ja"},
    "WikiMatrix": {"hi"},
}

REQUIRED_FIELDS = {
    "src", "tgt", "src_lang", "tgt_lang", "corpus"
}

random.seed(42)

counts = Counter()
samples = defaultdict(list)
errors = Counter()
total = 0

with INPUT_FILE.open("r", encoding="utf-8") as file:

    for line_number, line in enumerate(file, start=1):

        total += 1

        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            errors["json_invalido"] += 1
            continue

        if not REQUIRED_FIELDS.issubset(record):
            errors["campos_faltantes"] += 1
            continue

        corpus = record["corpus"]
        counts[corpus] += 1

        if not record["src"] or not record["tgt"]:
            errors["textos_vacios"] += 1

        if record["src_lang"] != "es":
            errors["idioma_origen_incorrecto"] += 1

        if record["tgt_lang"] not in EXPECTED_LANGUAGES.get(corpus, set()):
            errors["idioma_destino_incorrecto"] += 1

        # Muestra aleatoria de máximo 3 registros por corpus
        current_samples = samples[corpus]
        n = counts[corpus]

        if len(current_samples) < 3:
            current_samples.append(record)
        else:
            position = random.randrange(n)
            if position < 3:
                current_samples[position] = record


print("\n========== VALIDACIÓN ==========")
print(f"Registros leídos: {total:,}")

print("\nRegistros por corpus:")
for corpus, amount in counts.items():
    print(f"{corpus}: {amount:,}")

print("\nErrores encontrados:")
if errors:
    for error, amount in errors.items():
        print(f"{error}: {amount:,}")
else:
    print("No se encontraron errores estructurales.")

print("\n========== MUESTRAS ALEATORIAS ==========")

for corpus, records in samples.items():
    print(f"\n--- {corpus} ---")

    for i, record in enumerate(records, start=1):
        print(f"\nMuestra {i}")
        print("ES:", record["src"])
        print("Destino:", record["tgt"])
        print("Idioma:", record["tgt_lang"])

print("\nValidación finalizada.")
