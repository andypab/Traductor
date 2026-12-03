# Bitácora — Rol 4: Evaluación

## Resumen del rol
- **Rama Git:** `rol4-evaluacion`
- **Responsable:** Rol 4
- **Entregables principales:** `data/eval/frases_es.csv`, `src/evaluation/metrics.py`, `src/evaluation/roundtrip.py`, `src/evaluation/report.py`, `notebooks/04_evaluacion.ipynb`, reportes CSV/gráficas y sección de evaluación del informe.

---

## Registro de avances

### Preparación inicial (Días 1–3 adelantados)
- **Decisión:** Se crearon 80 frases en español en `data/eval/frases_es.csv` (8 frases × 10 categorías: `saludos`, `preguntas`, `negaciones`, `numeros_y_fechas`, `palabras_ambiguas`, `modismos`, `registro_formal`, `registro_informal`, `frases_largas`, `nombres_propios`).
  - *Nota:* Compartir este CSV con el Rol 1 cuanto antes para que `check_leakage.py` verifique cero fugas contra `train.jsonl`.
- **Decisión:** En `src/evaluation/metrics.py` se implementó:
  - Similitud coseno con `sentence-transformers/LaBSE` (soporte por lotes).
  - `chrF` con `sacrebleu` (en lugar de BLEU porque japonés y coreano no separan palabras con espacios).
  - Chequeos automáticos: rangos Unicode (`ko` Hangul, `ja` Hiragana/Katakana/CJK, `hi` Devanagari), conservación de números, verificación de no-copia y proporción de longitud.
- **Decisión:** En `src/evaluation/roundtrip.py` se soporta automáticamente `src.translator.nllb.NLLBTranslator` (Rol 2) y un `FallbackNLLBTranslator` con exactamente la misma firma de la sección 4.2 para poder correr el MVP base sin bloqueo.
- **Decisión:** En `src/evaluation/report.py` se implementó la generación de gráficas por idioma y categoría, tabla comparativa en Markdown, exportación de errores, muestra de calibración (30 pares) y muestra de evaluación humana (20 pares).

### Comandos verificados
```bash
# Ejecutar pruebas unitarias del módulo de evaluación
pytest tests/test_evaluation.py -v

# Correr evaluación completa del modelo base + generar gráficas y tabla (en Colab con GPU)
python -m src.evaluation.roundtrip --phrases data/eval/frases_es.csv --model-tag base --generate-report
```

### Pendientes por completar con el equipo
- [ ] Revisar/ajustar `data/eval/frases_es.csv` con el resto del equipo (15 frases por integrante si desean reemplazar algunas).
- [ ] Correr `notebooks/04_evaluacion.ipynb` en Colab GPU T4 para generar `resultados/roundtrip_base.csv` (Hito MVP Día 4).
- [ ] Etiquetar los 30 pares de `reports/muestra_calibracion_30.csv` y calibrar el umbral (Día 5).
- [ ] Correr evaluación con `OPUS-MT` (Día 6) y con el adaptador LoRA + `test.jsonl` (Día 7).
- [ ] Redactar análisis de errores final para el informe (Día 8).
