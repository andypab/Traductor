
import json
import unicodedata
from collections import defaultdict

INPUT = "data/processed/cleaned.jsonl"

def normalize(text):
    text = unicodedata.normalize("NFC", text)
    return " ".join(text.strip().split())

# Frase española -> número de traducciones por idioma
groups = defaultdict(lambda: defaultdict(int))

with open(INPUT, "r", encoding="utf-8") as file:
    for line in file:
        row = json.loads(line)

        if row["corpus"] != "TED2020":
            continue

        lang = row["tgt_lang"]

        if lang not in ("ko", "ja", "hi"):
            continue

        spanish = normalize(row["src"])
        groups[spanish][lang] += 1

pairs = [
    ("ko", "ja"),
    ("ko", "hi"),
    ("ja", "hi")
]

print("\n========== PARES SIN AMBIGÜEDAD ==========\n")

for lang_a, lang_b in pairs:
    shared = 0
    unique = 0
    ambiguous = 0

    for translations in groups.values():
        count_a = translations[lang_a]
        count_b = translations[lang_b]

        if count_a > 0 and count_b > 0:
            shared += 1

            if count_a == 1 and count_b == 1:
                unique += 1
            else:
                ambiguous += 1

    print(f"{lang_a} + {lang_b}")
    print("Coincidencias totales:", f"{shared:,}")
    print("Pares sin ambigüedad:", f"{unique:,}")
    print("Casos ambiguos:", f"{ambiguous:,}")
    print()

# Coincidencias únicas en los tres idiomas
triple_unique = sum(
    1 for translations in groups.values()
    if all(translations[lang] == 1 for lang in ("ko", "ja", "hi"))
)

print("========== TRIPLES SIN AMBIGÜEDAD ==========")
print("Pares utilizables en los tres idiomas:", f"{triple_unique:,}")
