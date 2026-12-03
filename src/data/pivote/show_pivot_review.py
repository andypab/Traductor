
import pandas as pd
import sys

INPUT = "data/processed/manual_review_pivot_labse.csv"

if len(sys.argv) != 3:
    print("Uso: python src/data/show_pivot_review.py <origen> <destino>")
    sys.exit(1)

src = sys.argv[1]
tgt = sys.argv[2]

df = pd.read_csv(INPUT).fillna("")

group = df[
    (df["src_lang"] == src) &
    (df["tgt_lang"] == tgt)
].sort_values("similarity")

if group.empty:
    print("No se encontraron registros para esa dirección.")
    sys.exit(1)

for index, row in group.iterrows():
    print("\n" + "=" * 65)
    print("ID:", index)
    print("Similitud:", row["similarity"])
    print(f'{row["src_lang"]} -> {row["tgt_lang"]}')
    print("\nORIGEN:")
    print(row["src"])
    print("\nDESTINO:")
    print(row["tgt"])
