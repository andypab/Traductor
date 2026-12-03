
import pandas as pd

INPUT = "data/processed/manual_review_pivot_labse.csv"

df = pd.read_csv(INPUT).fillna("")

directions = [
    ("ja", "ko"),
    ("ko", "ja"),
    ("ja", "hi"),
    ("hi", "ja"),
    ("hi", "ko"),
    ("ko", "hi")
]

for src, tgt in directions:
    group = df[
        (df["src_lang"] == src) &
        (df["tgt_lang"] == tgt)
    ].sort_values("similarity")

    print("\n" + "#" * 75)
    print(f" DIRECCIÓN: {src.upper()} -> {tgt.upper()}")
    print("#" * 75)

    for index, row in group.iterrows():
        print("\n" + "-" * 65)
        print(f"ID: {index} | Similitud: {row['similarity']}")
        print("\nORIGEN:")
        print(row["src"])
        print("\nDESTINO:")
        print(row["tgt"])

print("\n" + "#" * 75)
print("TOTAL DE REGISTROS MOSTRADOS:", len(df))
