
import pandas as pd
import shutil

FILE = "data/processed/manual_review_labse.csv"

# Crear respaldo
shutil.copy(FILE, FILE + ".bak")

# Leer CSV
df = pd.read_csv(FILE)

# Convertir las columnas de revisión a texto
df["evaluacion"] = df["evaluacion"].fillna("").astype(str)
df["observaciones"] = df["observaciones"].fillna("").astype(str)

# Seleccionar WikiMatrix es-hi
mask = (
    (df["corpus"] == "WikiMatrix") &
    (df["tgt_lang"] == "hi")
)

# Registrar clasificación
df.loc[mask, "evaluacion"] = "Desalineado"
df.loc[mask, "observaciones"] = (
    "El texto en hindi no conserva el tema ni el significado "
    "del original en español."
)

# Guardar
df.to_csv(FILE, index=False, encoding="utf-8-sig")

print("Revisión de WikiMatrix registrada.")
print("\nClasificaciones:")
print(df.loc[mask, "evaluacion"].value_counts())
print(f"\nTotal revisado: {mask.sum()}")
