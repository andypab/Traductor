
from pathlib import Path
import json
import unicodedata
from collections import Counter

ROOT = Path(__file__).resolve().parents[4]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"

MIN_LENGTH = 3
MAX_LENGTH = 100
MAX_LENGTH_RATIO = 3.5

CORPORA = [
    ("TED2020", "es-ko", "TED2020.es-ko.es", "TED2020.es-ko.ko", "ko"),
    ("TED2020", "es-ja", "TED2020.es-ja.es", "TED2020.es-ja.ja", "ja"),
    ("TED2020", "es-hi", "TED2020.es-hi.es", "TED2020.es-hi.hi", "hi"),
    ("QED", "es-hi", "QED.es-hi.es", "QED.es-hi.hi", "hi"),
    ("Tatoeba", "es-ja", "Tatoeba.es-ja.es", "Tatoeba.es-ja.ja", "ja"),
    ("WikiMatrix", "es-hi", "WikiMatrix.es-hi.es", "WikiMatrix.es-hi.hi", "hi"),
]


def normalize(text):
    text = unicodedata.normalize("NFC", text)
    return " ".join(text.strip().split())


def count_length(text, language):
    if language == "ja":
        return sum(
            unicodedata.category(c)[0] in ("L", "N")
            for c in text
        )

    return len(text.split())


def script_ratio(text, language):
    letters = [c for c in text if c.isalpha()]

    if not letters:
        return 0

    if language == "es":
        valid = sum(
            "LATIN" in unicodedata.name(c, "")
            for c in letters
        )

    elif language == "ko":
        valid = sum(
            0xAC00 <= ord(c) <= 0xD7A3
            or 0x1100 <= ord(c) <= 0x11FF
            or 0x3130 <= ord(c) <= 0x318F
            for c in letters
        )

    elif language == "ja":
        valid = sum(
            0x3040 <= ord(c) <= 0x30FF
            or 0x4E00 <= ord(c) <= 0x9FFF
            for c in letters
        )

    elif language == "hi":
        valid = sum(
            0x0900 <= ord(c) <= 0x097F
            for c in letters
        )

    else:
        return 0

    return valid / len(letters)


def valid_pair(es, target, target_lang):
    if not es or not target:
        return False, "vacios"

    if es.casefold() == target.casefold():
        return False, "identicos"

    es_length = count_length(es, "es")
    target_length = count_length(target, target_lang)

    if not (MIN_LENGTH <= es_length <= MAX_LENGTH):
        return False, "longitud_es"

    if not (MIN_LENGTH <= target_length <= MAX_LENGTH):
        return False, "longitud_destino"

    # Para japonés no comparamos caracteres contra palabras.
    if target_lang == "ja":
        ratio = es_length / max(target_length / 2, 1)
    else:
        ratio = max(es_length, target_length) / min(
            es_length, target_length
        )

    if ratio > MAX_LENGTH_RATIO:
        return False, "proporcion_longitud"

    if script_ratio(es, "es") < 0.5:
        return False, "alfabeto_es"

    if script_ratio(target, target_lang) < 0.3:
        return False, "alfabeto_destino"

    return True, "aceptado"


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    output_path = PROCESSED_DIR / "cleaned.jsonl"

    seen = set()
    stats = Counter()

    with output_path.open("w", encoding="utf-8") as output:

        for corpus, pair, es_file, target_file, target_lang in CORPORA:

            folder = RAW_DIR / corpus / pair

            es_path = folder / es_file
            target_path = folder / target_file

            print(f"\nProcesando {corpus} ({pair})...")

            corpus_stats = Counter()

            with es_path.open(
                "r", encoding="utf-8-sig", errors="replace"
            ) as es_input, target_path.open(
                "r", encoding="utf-8-sig", errors="replace"
            ) as target_input:

                for es_line, target_line in zip(
                    es_input, target_input, strict=True
                ):

                    stats["originales"] += 1
                    corpus_stats["originales"] += 1

                    es = normalize(es_line)
                    target = normalize(target_line)

                    is_valid, reason = valid_pair(
                        es, target, target_lang
                    )

                    if not is_valid:
                        stats[reason] += 1
                        corpus_stats[reason] += 1
                        continue

                    key = (es.casefold(), target_lang, target)

                    if key in seen:
                        stats["duplicados"] += 1
                        corpus_stats["duplicados"] += 1
                        continue

                    seen.add(key)

                    record = {
                        "src": es,
                        "tgt": target,
                        "src_lang": "es",
                        "tgt_lang": target_lang,
                        "corpus": corpus
                    }

                    output.write(
                        json.dumps(record, ensure_ascii=False) + "\n"
                    )

                    stats["conservados"] += 1
                    corpus_stats["conservados"] += 1

            print(
                f"Originales: {corpus_stats['originales']:,} | "
                f"Conservados: {corpus_stats['conservados']:,}"
            )

    print("\n========== RESUMEN DE LIMPIEZA ==========")

    for reason, amount in stats.items():
        print(f"{reason}: {amount:,}")

    print(f"\nArchivo generado: {output_path}")
    print("Limpieza finalizada.")


if __name__ == "__main__":
    main()
