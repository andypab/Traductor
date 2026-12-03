
import pandas as pd

FILE = "data/processed/manual_review_labse.csv"

df = pd.read_csv(FILE).fillna("")

print("\n========== ESTADO DE LA REVISIÓN MANUAL ==========\n")

groups = [
    ("QED", "hi"),
    ("TED2020", "hi"),
    ("TED2020", "ja"),
    ("TED2020", "ko"),
    ("Tatoeba", "ja"),
    ("WikiMatrix", "hi"),
]

for corpus, lang in groups:
    group = df[
        (df["corpus"] == corpus) &
        (df["tgt_lang"] == lang)
    ]

    print(f"\n{corpus} es-{lang}")
    print("Registros:", len(group))
    print("Sin evaluar:", (group["evaluacion"].astype(str).str.strip() == "").sum())

    print(group["evaluacion"].value_counts().to_string())

print("\n========== TOTAL ==========")
print("Registros:", len(df))
print(
    "Sin evaluar:",
    (df["evaluacion"].astype(str).str.strip() == "").sum()
)
