
import json
import sqlite3
import tempfile
import os
from pathlib import Path

INPUT = Path("data/processed/multilingual_pre_split.jsonl")

# Base de datos temporal para auditar sin cargar
# los 2.4 millones de registros en memoria.
fd, db_path = tempfile.mkstemp(suffix=".sqlite")
os.close(fd)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    cursor.execute("""
        CREATE TABLE records (
            src TEXT,
            tgt TEXT,
            src_lang TEXT,
            tgt_lang TEXT,
            corpus TEXT,
            pivot_id TEXT
        )
    """)

    batch = []
    total = 0

    with INPUT.open("r", encoding="utf-8") as file:
        for line in file:
            row = json.loads(line)

            batch.append((
                row["src"],
                row["tgt"],
                row["src_lang"],
                row["tgt_lang"],
                row["corpus"],
                row["pivot_id"]
            ))

            total += 1

            if len(batch) >= 10000:
                cursor.executemany(
                    "INSERT INTO records VALUES (?, ?, ?, ?, ?, ?)",
                    batch
                )
                conn.commit()
                batch.clear()

    if batch:
        cursor.executemany(
            "INSERT INTO records VALUES (?, ?, ?, ?, ?, ?)",
            batch
        )
        conn.commit()

    print("\n========== AUDITORÍA DE DUPLICADOS ==========\n")
    print("Registros analizados:", f"{total:,}")

    # Agrupar por par de traducción y dirección.
    cursor.execute("""
        SELECT
            COUNT(*),
            COUNT(DISTINCT pivot_id),
            COUNT(DISTINCT corpus)
        FROM records
        GROUP BY src, tgt, src_lang, tgt_lang
    """)

    repeated_keys = 0
    extra_records = 0
    multiple_pivot = 0
    records_in_multiple_pivots = 0
    multiple_corpora = 0

    for count, pivot_count, corpus_count in cursor:
        if count > 1:
            repeated_keys += 1
            extra_records += count - 1

        if pivot_count > 1:
            multiple_pivot += 1
            records_in_multiple_pivots += count

        if corpus_count > 1:
            multiple_corpora += 1

    print("Pares repetidos:", f"{repeated_keys:,}")
    print("Registros duplicados adicionales:", f"{extra_records:,}")
    print("Pares asociados a varios pivot_id:", f"{multiple_pivot:,}")
    print(
        "Registros en esos pares:",
        f"{records_in_multiple_pivots:,}"
    )
    print("Pares presentes en varios corpus:", f"{multiple_corpora:,}")

    print("\nAuditoría terminada.")

finally:
    conn.close()
    os.remove(db_path)
