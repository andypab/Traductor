
import pandas as pd

INPUT_FILE = "data/processed/audit_labse.csv"

df = pd.read_csv(INPUT_FILE)

thresholds = [0.40, 0.50, 0.60, 0.70]

results = []

# Agrupar por corpus e idioma destino
for (corpus, language), data in df.groupby(["corpus", "tgt_lang"]):

    scores = data["similarity"].dropna()
    total = len(scores)

    row = {
        "Corpus": corpus,
        "Idioma destino": language,
        "Muestra": total,
        "Promedio": scores.mean(),
        "Mediana": scores.median()
    }

    for threshold in thresholds:
        count = (scores < threshold).sum()
        percentage = (count / total) * 100 if total else 0

        row[f"< {threshold:.2f} cantidad"] = count
        row[f"< {threshold:.2f} (%)"] = percentage

    results.append(row)

summary = pd.DataFrame(results)

print("\n========== DISTRIBUCIÓN DE SIMILITUD LABSE ==========\n")
print(summary.round(2).to_string(index=False))

output_file = "data/processed/labse_threshold_analysis.csv"
summary.to_csv(output_file, index=False)

print(f"\nResultados guardados en: {output_file}")
