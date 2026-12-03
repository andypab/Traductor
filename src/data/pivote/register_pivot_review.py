
import pandas as pd
from pathlib import Path

INPUT = Path("data/processed/manual_review_pivot_labse.csv")

# Clasificación basada en los IDs mostrados durante la revisión.
classifications = {
    ("ja", "ko"): {
        "Correcto": [34, 40, 72, 76, 92, 100],
        "Parcialmente correcto": [6, 47, 51, 62, 81, 85, 88, 95, 99],
        "Desalineado": [11, 18, 20, 71, 93]
    },
    ("ko", "ja"): {
        "Correcto": [0, 21, 33, 87, 94, 96, 98],
        "Parcialmente correcto": [12, 16, 19, 28, 32, 75, 78, 82, 90, 102, 105, 107],
        "Desalineado": [57]
    },
    ("ja", "hi"): {
        "Correcto": [13, 30, 43, 46, 49, 56, 65, 66, 68],
        "Parcialmente correcto": [7, 14, 22, 23, 25, 37, 38, 44, 59],
        "Desalineado": [1, 27]
    },
    ("hi", "ja"): {
        "Correcto": [17, 42, 45, 48, 50, 53, 67, 70],
        "Parcialmente correcto": [8, 9, 31, 39, 54, 55, 60],
        "Desalineado": [2, 3, 4, 10, 15]
    },
    ("hi", "ko"): {
        "Correcto": [35, 41, 58, 69, 74, 84, 86, 91, 104, 108, 109, 112, 115, 117],
        "Parcialmente correcto": [24, 26, 64, 101],
        "Desalineado": [103, 118]
    },
    ("ko", "hi"): {
        "Correcto": [36, 52, 61, 73, 110, 111, 113, 116],
        "Parcialmente correcto": [5, 29, 63, 77, 79, 80, 83, 89, 97, 106, 114, 119],
        "Desalineado": []
    }
}

df = pd.read_csv(INPUT)

# Evitar problemas de tipos de datos al completar campos vacíos.
df["evaluacion"] = df["evaluacion"].astype("string").fillna("")
df["observaciones"] = df["observaciones"].astype("string").fillna("")

# Registrar las evaluaciones por ID y dirección.
for (src, tgt), categories in classifications.items():
    for category, ids in categories.items():
        for idx in ids:
            if idx not in df.index:
                raise ValueError(f"ID inexistente: {idx}")

            row = df.loc[idx]

            if row["src_lang"] != src or row["tgt_lang"] != tgt:
                raise ValueError(
                    f"El ID {idx} no corresponde a {src} -> {tgt}"
                )

            df.at[idx, "evaluacion"] = category

            if category == "Correcto":
                observation = "Conserva el significado principal del texto original."
            elif category == "Parcialmente correcto":
                observation = "Conserva parte del significado, pero presenta omisiones o diferencias."
            else:
                observation = "El texto destino no conserva el significado del texto original."

            df.at[idx, "observaciones"] = observation

df.to_csv(INPUT, index=False, encoding="utf-8")

print("\n========== REVISIÓN MANUAL DEL PIVOTE ==========\n")

print(df.groupby(
    ["src_lang", "tgt_lang", "evaluacion"]
).size().to_string())

print("\n========== TOTALES ==========")
print(df["evaluacion"].value_counts().to_string())

print("\nRegistros evaluados:", df["evaluacion"].ne("").sum())
print("Archivo actualizado:", INPUT)
