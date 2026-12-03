# Protocolo de evaluación humana y calibración de umbral (Rol 4 — Día 5)

## 1. Calibración del umbral de "conserva significado" (30 pares)

1. Tras correr el modelo base, se genera automáticamente `reports/muestra_calibracion_30.csv`.
2. Para cada fila, comparar la frase original (`es`) con la frase regresada (`vuelta`) y llenar `conserva_manual`:
   - `1`: conserva la idea principal sin cambiar el sentido ni perder datos críticos (negaciones, números, sujetos).
   - `0`: pierde el sentido, invierte la negación, altera números/entidades o queda ininteligible.
3. Ejecutar:
   ```bash
   python -m src.evaluation.report --calibrate reports/muestra_calibracion_30.csv
   ```
4. Registrar el umbral óptimo obtenido (por defecto se parte de `0.80`) en `docs/bitacora_rol4.md` y usarlo en el reporte final con `--threshold <valor>`.

---

## 2. Protocolo de evaluación humana (20 muestras, 2 evaluadores)

Archivo de trabajo: `reports/muestra_humana_20.csv` (20 frases muestreadas aleatoriamente con semilla fija).

Dos integrantes del equipo evalúan de forma independiente cada fila (sin ver la calificación del otro) usando la siguiente escala de 1 a 5:

| Puntaje | Definición |
|---:|---|
| **5** | **Excelente:** conserva todo el significado, los matices y la naturalidad en español. |
| **4** | **Buena:** conserva el significado completo con pequeños cambios de estilo o palabras menos naturales. |
| **3** | **Aceptable:** se entiende la idea general, pero falta algún matiz, registro de cortesía o detalle menor. |
| **2** | **Deficiente:** solo conserva parte del mensaje; hay errores claros de sentido, números o estructura. |
| **1** | **Incorrecta:** no conserva el significado, contradice la frase original (ej. pierde una negación) o es ininteligible. |

*Si algún integrante conoce hablantes nativos o avanzados de coreano, japonés o hindi, se les puede pedir revisar directamente la columna `ida` en una submuestra.*

### Reporte de acuerdo
Al terminar ambos evaluadores:
- Calcular el puntaje promedio por idioma pivote (`ko`, `ja`, `hi`).
- Reportar el acuerdo entre evaluadores (porcentaje de coincidencias exactas o con diferencia ≤ 1 punto).
- Contrastar el puntaje humano contra `sim_vuelta` (LaBSE) para documentar falsos positivos/negativos.

---

## 3. Limitaciones obligatorias para el informe final

1. **La ida y vuelta no prueba calidad por sí sola:** dos errores pueden cancelarse entre sí, y un traductor que solo copie la entrada obtendría similitud perfecta (por eso añadimos `sim_ida`, `escritura_ok` y `copia_ok`).
2. **Pérdida de matices sin equivalente directo:** el español distingue *tú/usted*, mientras que coreano y japonés tienen múltiples niveles de cortesía; además, el japonés suele omitir el sujeto.
3. **Permisividad de LaBSE:** los embeddings multilingües asignan puntuaciones altas a paráfrasis cercanas aunque falte un detalle puntual o cambie ligeramente el registro.
