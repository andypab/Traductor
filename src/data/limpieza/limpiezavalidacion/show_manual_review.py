import pandas as pd

INPUT_FILE = "data/processed/manual_review_labse.csv"
df = pd.read_csv(INPUT_FILE)

group = df[
    (df["corpus"] == "QED") &
    (df["tgt_lang"] == "hi")
].sort_values("similarity")

print("\n========== REVISIÓN QED ES-HI ==========\n")

for index, row in group.iterrows():
    print(f"\nID: {index}")
    print(f"Similitud LaBSE: {row['similarity']:.4f}")
    print(f"ESPAÑOL: {row['src']}")
    print(f"HINDI: {row['tgt']}")
    print("-" * 80)