# Bitácora — Rol 4: Evaluación

## Resumen del rol
- **Rama Git:** `rol4-evaluacion`
- **Responsable:** Rol 4
- **Entregables principales:** `data/eval/frases_es.csv`, `src/evaluation/metrics.py`, `src/evaluation/roundtrip.py`, `src/evaluation/report.py`, `notebooks/04_evaluacion.ipynb`, `docs/protocolo_evaluacion_humana.md`, `docs/informe_rol4.md`, gráficas/tabla en `reports/` y archivos de resultados en Drive (`resultados/` y `reports_rol4/`).

---

## 1. Decisiones técnicas tomadas

- **Conjunto de prueba (`data/eval/frases_es.csv`):** Se redactaron desde cero 80 frases en español distribuidas equitativamente en 10 categorías (8 frases por categoría): `saludos`, `preguntas`, `negaciones`, `numeros_y_fechas`, `palabras_ambiguas`, `modismos`, `registro_formal`, `registro_informal`, `frases_largas` y `nombres_propios`, cumpliendo el contrato 4.3 (`id,categoria,frase_es,notas`).
- **Métricas (`src/evaluation/metrics.py`):**
  - Similitud semántica coseno con `sentence-transformers/LaBSE` (tanto `sim_vuelta` entre `es` y `vuelta`, como `sim_ida` entre `es` y la traducción intermedia en `ko`/`ja`/`hi`).
  - `chrF` a nivel de oración y corpus con `sacrebleu` (preferido sobre BLEU porque japonés y coreano no separan palabras con espacios y `chrF` evalúa n-gramas de caracteres).
  - Chequeos automáticos deterministas: rangos Unicode (`ko` Hangul `AC00-D7A3`, `ja` Hiragana/Katakana `3040-30FF` y CJK `4E00-9FFF`, `hi` Devanagari `0900-097F`), conservación de números (`numeros_ok`), verificación de no-copia (`copia_ok`) y proporción de longitud.
- **Evaluación asimétrica de OPUS-MT (`src/evaluation/roundtrip.py`):** El backend `OPUSMTTranslator` del Rol 2 cubre únicamente `ko->es` (`Helsinki-NLP/opus-mt-ko-es`) y `ja->es` (`Helsinki-NLP/opus-mt-ja-es`). Para evaluarlo de forma justa y reproducible sin inventar pares inexistentes, se agregó `run_backtranslation_from_base` (`--from-base-csv`), que reutiliza la columna `ida` generada por NLLB en `roundtrip_base.csv` y evalúa la traducción de regreso al español (`ko->es`, `ja->es`), omitiendo `hi` con aviso; además de evaluarlo directamente sobre `test.jsonl`.
- **Umbral de conservación:** Se utilizó `sim_vuelta >= 0.80` como umbral base en los reportes comparativos.

---

## 2. Registro cronológico e incidencias resueltas

1. **Desfase binario `numpy`/`pandas` en entorno local Windows:**
   - *Problema:* Al intentar ejecutar `pytest` en Windows local surgió `ValueError: numpy.dtype size changed`.
   - *Solución:* Se validó localmente la sintaxis con `py_compile` y las funciones puras de `metrics.py`, y se ejecutó toda la evaluación con modelos reales en **Google Colab con GPU NVIDIA Tesla T4** (15 GB VRAM), donde todas las dependencias son compatibles.
2. **Lectura de archivos compartidos en Google Drive desde Colab:**
   - *Problema:* La carpeta compartida `traductor-multilingue` y `Rol3_entrenamiento/adaptador_final` no aparecían inicialmente bajo `/content/drive/MyDrive/`, y `glob` en Python no seguía el acceso directo sin ruta explícita.
   - *Solución:* Se añadió acceso directo de `traductor-multilingue` a *Mi unidad* en Google Drive, apuntando directamente a `/content/drive/MyDrive/traductor-multilingue/dataset_multilingue/test.jsonl` y `/content/drive/MyDrive/traductor-multilingue/Rol3_entrenamiento/adaptador_final`.
3. **Integración con el Rol 2 (`OPUSMTTranslator`):**
   - *Problema:* En `origin/rol2-motor:src/translator/opus_mt.py` la clase se nombró `OPUSMTTranslator` (mayúsculas) y solo soporta `ko->es` y `ja->es`.
   - *Solución:* Se actualizó `load_translator` en `src/evaluation/roundtrip.py` para importar `OPUSMTTranslator` (con `FallbackOPUSMTTranslator` de respaldo mientras se completa el merge a `main`) y se añadió el modo `--from-base-csv`.
4. **Advertencias menores durante ejecución en Colab:**
   - `transformers` mostró el aviso `Both max_new_tokens (=256) and max_length (=200) seem to have been set` y `peft` mostró un warning de `torchao 0.10.0`; durante `direct_chrf_finetuned` hubo dos reintentos internos de caché CUDA sin abortar la ejecución. Todas las evaluaciones terminaron correctamente y guardaron sus archivos en Drive.

---

## 3. Resultados finales obtenidos

### 3.1 Evaluación de ida y vuelta (`data/eval/frases_es.csv`, umbral `sim_vuelta >= 0.80`)

| Modelo | Pivote | N | Sim. vuelta (LaBSE) | Sim. ida (LaBSE) | chrF | % Conserva | % Escritura OK | % Números OK | % No copia |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| base | hi | 80 | 0.947 | 0.909 | 66.37 | 97.5% | 100.0% | 97.5% | 100.0% |
| base | ja | 80 | 0.895 | 0.846 | 58.01 | 83.8% | 100.0% | 96.2% | 100.0% |
| base | ko | 80 | 0.880 | 0.868 | 54.34 | 80.0% | 100.0% | 95.0% | 100.0% |
| **base (global)** | **todos** | **240** | **0.907** | **0.874** | **59.57** | **87.1%** | **100.0%** | **96.2%** | **100.0%** |
| opus_mt | ja | 80 | 0.839 | 0.846 | 50.12 | 71.2% | 100.0% | 96.2% | 100.0% |
| opus_mt | ko | 80 | 0.864 | 0.868 | 52.57 | 77.5% | 100.0% | 96.2% | 100.0% |
| **opus_mt (global)** | **todos** | **160** | **0.852** | **0.857** | **51.35** | **74.4%** | **100.0%** | **96.2%** | **100.0%** |
| finetuned | hi | 80 | 0.944 | 0.911 | 64.69 | 97.5% | 100.0% | 97.5% | 100.0% |
| finetuned | ja | 80 | 0.884 | 0.834 | 54.15 | 83.8% | 100.0% | 95.0% | 100.0% |
| finetuned | ko | 80 | 0.880 | 0.874 | 54.41 | 80.0% | 100.0% | 96.2% | 100.0% |
| **finetuned (global)** | **todos** | **240** | **0.903** | **0.873** | **57.75** | **87.1%** | **100.0%** | **96.2%** | **100.0%** |

### 3.2 Evaluación directa (`chrF` de corpus sobre `test.jsonl`, máx. 200 pares por dirección)

| Dirección | NLLB Base | OPUS-MT | LoRA Fine-tuned | Δ (LoRA vs Base) |
|---|---:|---:|---:|---:|
| `es->hi` | 38.78 | — | 39.23 | +0.45 |
| `es->ja` | 20.80 | — | 21.20 | +0.40 |
| `es->ko` | 25.17 | — | 25.12 | -0.05 |
| `hi->es` | 47.40 | — | 48.19 | +0.79 |
| `hi->ja` | 19.03 | — | 18.67 | -0.36 |
| `hi->ko` | 21.93 | — | 22.08 | +0.15 |
| `ja->es` | 39.38 | 32.62 | 39.71 | +0.33 |
| `ja->hi` | 30.99 | — | 31.10 | +0.11 |
| `ja->ko` | 20.32 | — | 20.36 | +0.04 |
| `ko->es` | 45.67 | 46.48 | 45.68 | +0.01 |
| `ko->hi` | 34.31 | — | 34.10 | -0.21 |
| `ko->ja` | 21.54 | — | 22.07 | +0.53 |
| **Promedio 12 dir.** | **30.44** | — | **30.63** | **+0.18** |

---

## 4. Comandos reproducibles ejecutados

```bash
# 1. Evaluación del modelo base (ida y vuelta)
python -m src.evaluation.roundtrip \
  --phrases data/eval/frases_es.csv \
  --model-tag base \
  --backend nllb \
  --batch-size 16 \
  --output-dir "$RESULTADOS_DIR"

# 2. Evaluación de OPUS-MT (vuelta desde base + chrF directo en test.jsonl)
python -m src.evaluation.roundtrip \
  --backend opus_mt \
  --model-tag opus_mt \
  --from-base-csv "$RESULTADOS_DIR/roundtrip_base.csv" \
  --test-jsonl "$DRIVE_BASE/dataset_multilingue/test.jsonl" \
  --batch-size 32 \
  --output-dir "$RESULTADOS_DIR"

# 3. Evaluación del modelo fine-tuned con LoRA (ida y vuelta + chrF directo en test.jsonl)
python -m src.evaluation.roundtrip \
  --phrases data/eval/frases_es.csv \
  --model-tag finetuned \
  --backend nllb \
  --adapter-path "$ADAPTER_PATH" \
  --test-jsonl "$DRIVE_BASE/dataset_multilingue/test.jsonl" \
  --batch-size 32 \
  --output-dir "$RESULTADOS_DIR"

# 4. Generación de tabla comparativa, gráficas y archivos de error
python -m src.evaluation.report \
  --inputs base="$RESULTADOS_DIR/roundtrip_base.csv" \
           opus_mt="$RESULTADOS_DIR/roundtrip_opus_mt.csv" \
           finetuned="$RESULTADOS_DIR/roundtrip_finetuned.csv" \
  --reports-dir reports \
  --threshold 0.80
```

---

## 5. Estado de entregables (Rol 4)

- [x] `data/eval/frases_es.csv` (80 frases en 10 categorías).
- [x] `src/evaluation/metrics.py`, `src/evaluation/roundtrip.py`, `src/evaluation/report.py`.
- [x] `notebooks/04_evaluacion.ipynb` ejecutado en Colab con GPU Tesla T4.
- [x] `resultados/roundtrip_base.csv`, `roundtrip_opus_mt.csv`, `roundtrip_finetuned.csv` y `direct_chrf_*.json` respaldados en Drive.
- [x] `reports/tabla_comparativa.md`, `reports/comparativa_modelos.png`, `reports/sim_por_categoria_finetuned.png` guardados en el repositorio.
- [x] `docs/informe_rol4.md` con metodología, resultados, análisis de errores por categoría/idioma y limitaciones.
- [ ] Calibración manual de umbral (`reports/muestra_calibracion_30.csv`) y evaluación humana de 20 muestras (`docs/protocolo_evaluacion_humana.md`): diseñadas y listas como validación complementaria / trabajo futuro (según prioridad de recortes de la Sección 10).
