
import pandas as pd
from pathlib import Path

INPUT = Path("data/processed/pivot_labse_audit.csv")
OUTPUT = Path("data/processed/manual_review_pivot_labse.csv")

df = pd.read_csv(INPUT)

# Seleccionar los 20 pares con menor similitud por dirección
review = (
    df.sort_values("similarity", ascending=True)
    .groupby(["src_lang", "tgt_lang"], group_keys=False)
    .head(20)
    .copy()
)

# Agregar columnas para registrar la revisión
review["evaluacion"] = ""
review["observaciones"] = ""

review.to_csv(OUTPUT, index=False, encoding="utf-8")

print("========== MUESTRA PARA REVISIÓN MANUAL ==========")
print("Total de pares:", len(review))

for (src, tgt), group in review.groupby(["src_lang", "tgt_lang"]):
    print(f"{src} -> {tgt}: {len(group)} pares")

print("\nArchivo generado:")
print(OUTPUT)
