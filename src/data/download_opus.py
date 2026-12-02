
from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile
import shutil

# Directorio raíz del repositorio
ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"

# Corpus seleccionados y sus enlaces de descarga
CORPORA = [
    {
        "name": "TED2020",
        "pair": "es-ko",
        "version": "v1",
        "url": "https://object.pouta.csc.fi/OPUS-TED2020/v1/moses/es-ko.txt.zip",
    },
    {
        "name": "TED2020",
        "pair": "es-ja",
        "version": "v1",
        "url": "https://object.pouta.csc.fi/OPUS-TED2020/v1/moses/es-ja.txt.zip",
    },
    {
        "name": "TED2020",
        "pair": "es-hi",
        "version": "v1",
        "url": "https://object.pouta.csc.fi/OPUS-TED2020/v1/moses/es-hi.txt.zip",
    },
    {
        "name": "QED",
        "pair": "es-hi",
        "version": "v2.0a",
        "url": "https://object.pouta.csc.fi/OPUS-QED/v2.0a/moses/es-hi.txt.zip",
    },
    {
        "name": "Tatoeba",
        "pair": "es-ja",
        "version": "v2026-07-08",
        "url": "https://object.pouta.csc.fi/OPUS-Tatoeba/v2026-07-08/moses/es-ja.txt.zip",
    },
    {
        "name": "WikiMatrix",
        "pair": "es-hi",
        "version": "v1",
        "url": "https://object.pouta.csc.fi/OPUS-WikiMatrix/v1/moses/es-hi.txt.zip",
    },
]


def download_and_extract(corpus):
    name = corpus["name"]
    pair = corpus["pair"]
    version = corpus["version"]
    url = corpus["url"]

    destination = RAW_DIR / name / pair
    destination.mkdir(parents=True, exist_ok=True)

    zip_path = destination / f"{name}_{pair}_{version}.zip"

    print(f"\nDescargando {name} ({pair})...")

    if zip_path.exists():
        print("El ZIP ya existe. Se conserva y se omite la descarga.")
    else:
        urlretrieve(url, zip_path)
        print(f"Descarga completada: {zip_path.name}")

    print("Extrayendo archivos...")

    with ZipFile(zip_path, "r") as zip_file:
        zip_file.extractall(destination)

    print(f"Extracción completada en: {destination}")


def main():
    for corpus in CORPORA:
        try:
            download_and_extract(corpus)
        except Exception as error:
            print(
                f"ERROR en {corpus['name']} ({corpus['pair']}): {error}"
            )

    print("\nProceso de descarga finalizado.")


if __name__ == "__main__":
    main()
