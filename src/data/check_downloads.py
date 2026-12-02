
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"

CORPORA = [
    ("TED2020", "es-ko", "TED2020.es-ko.es", "TED2020.es-ko.ko"),
    ("TED2020", "es-ja", "TED2020.es-ja.es", "TED2020.es-ja.ja"),
    ("TED2020", "es-hi", "TED2020.es-hi.es", "TED2020.es-hi.hi"),
    ("QED", "es-hi", "QED.es-hi.es", "QED.es-hi.hi"),
    ("Tatoeba", "es-ja", "Tatoeba.es-ja.es", "Tatoeba.es-ja.ja"),
    ("WikiMatrix", "es-hi", "WikiMatrix.es-hi.es", "WikiMatrix.es-hi.hi"),
]


def count_lines(file_path):
    """Cuenta las líneas de un archivo sin cargarlo completo en memoria."""
    with open(file_path, "r", encoding="utf-8", errors="replace") as file:
        return sum(1 for _ in file)


def main():
    print("=" * 65)
    print("VERIFICACIÓN DE ARCHIVOS PARALELOS OPUS")
    print("=" * 65)

    results = []

    for corpus, pair, source_name, target_name in CORPORA:
        folder = RAW_DIR / corpus / pair
        source_file = folder / source_name
        target_file = folder / target_name

        print(f"\nCorpus: {corpus} | Par: {pair}")

        if not source_file.exists() or not target_file.exists():
            print("ERROR: falta uno o ambos archivos.")
            results.append((corpus, pair, None, None, "ARCHIVO FALTANTE"))
            continue

        source_lines = count_lines(source_file)
        target_lines = count_lines(target_file)

        if source_lines == target_lines:
            status = "ALINEACIÓN CORRECTA"
        else:
            status = "REVISAR: DIFERENCIA DE LÍNEAS"

        print(f"Español: {source_lines:,} líneas")
        print(f"Destino: {target_lines:,} líneas")
        print(f"Estado: {status}")

        results.append(
            (corpus, pair, source_lines, target_lines, status)
        )

    print("\n" + "=" * 65)
    print("RESUMEN")
    print("=" * 65)

    for corpus, pair, source, target, status in results:
        print(f"{corpus} ({pair}): {status}")

    correct = sum(
        1 for result in results
        if result[4] == "ALINEACIÓN CORRECTA"
    )

    print(f"\nPares verificados correctamente: {correct}/{len(CORPORA)}")


if __name__ == "__main__":
    main()
