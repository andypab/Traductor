
import pandas as pd

# Archivo original de la auditoría
INPUT_FILE = "data/processed/audit_labse.csv"

# Archivo de salida
OUTPUT_FILE = "data/processed/manual_review_labse.csv"

# Número de pares que revisaremos por grupo
N_PAIRS = 20

df = pd.read_csv(INPUT_FILE)

# Ordenar cada grupo por similitud ascendente
review = (
    df.sort_values("similarity", ascending=True)
    .groupby(["corpus", "tgt_lang"], group_keys=False)
    .head(N_PAIRS)
    .copy()
)

# Agregar columnas para registrar la revisión manual
review["evaluacion"] = ""
review["observaciones"] = ""

# Ordenar para facilitar la lectura
review = review.sort_values(
    ["corpus", "tgt_lang", "similarity"]
)

# Guardar archivo
review.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

print("========== PARES PARA REVISIÓN MANUAL ==========")
print(f"Total de pares extraídos: {len(review)}")
print(f"Grupos: {review.groupby(['corpus', 'tgt_lang']).ngroups}")

print("\nPares por grupo:")
print(
    review.groupby(["corpus", "tgt_lang"])
    .size()
    .to_string()
)

print(f"\nArchivo guardado en: {OUTPUT_FILE}")
