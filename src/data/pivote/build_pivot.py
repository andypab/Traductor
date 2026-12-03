
import json
import unicodedata
import hashlib
from collections import defaultdict
from itertools import combinations
from pathlib import Path

INPUT = Path("data/processed/cleaned.jsonl")
OUTPUT = Path("data/processed/pivot_pairs.jsonl")

LANGUAGES = ("ko", "ja", "hi")

def normalize(text):
    text = unicodedata.normalize("NFC", text)
    return " ".join(text.strip().split())

def make_pivot_id(spanish):
    return hashlib.sha256(
        spanish.encode("utf-8")
    ).hexdigest()

groups = defaultdict(lambda: defaultdict(list))

with INPUT.open("r", encoding="utf-8") as file:
    for line in file:
        row = json.loads(line)

        if row["corpus"] != "TED2020":
            continue

        lang = row["tgt_lang"]

        if lang not in LANGUAGES:
            continue

        spanish = normalize(row["src"])
        target = normalize(row["tgt"])

        if spanish and target:
            groups[spanish][lang].append(target)

generated = []
seen = set()
counts = defaultdict(int)

for spanish, translations in groups.items():

    pivot_id = make_pivot_id(spanish)

    for lang_a, lang_b in combinations(LANGUAGES, 2):

        translations_a = translations[lang_a]
        translations_b = translations[lang_b]

        if len(translations_a) != 1 or len(translations_b) != 1:
            continue

        text_a = translations_a[0]
        text_b = translations_b[0]

        if not text_a or not text_b or text_a == text_b:
            continue

        directions = [
            (text_a, text_b, lang_a, lang_b),
            (text_b, text_a, lang_b, lang_a)
        ]

        for src, tgt, src_lang, tgt_lang in directions:

            key = (src, tgt, src_lang, tgt_lang)

            if key in seen:
                continue

            seen.add(key)

            generated.append({
                "src": src,
                "tgt": tgt,
                "src_lang": src_lang,
                "tgt_lang": tgt_lang,
                "corpus": "TED2020_pivot",
                "pivot_id": pivot_id
            })

            counts[(src_lang, tgt_lang)] += 1

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open("w", encoding="utf-8") as file:
    for row in generated:
        file.write(json.dumps(row, ensure_ascii=False) + "\n")

print("\n========== CONSTRUCCIÓN DEL PIVOTE ==========\n")

for lang_a, lang_b in combinations(LANGUAGES, 2):
    print(f"{lang_a} -> {lang_b}: {counts[(lang_a, lang_b)]:,}")
    print(f"{lang_b} -> {lang_a}: {counts[(lang_b, lang_a)]:,}")

print("\nTotal de registros:", f"{len(generated):,}")
print("Grupos de pivote:", len(set(row["pivot_id"] for row in generated)))
print("Archivo:", OUTPUT)
