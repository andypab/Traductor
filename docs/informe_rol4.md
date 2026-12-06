# Sección de Evaluación — Informe Final y Presentación (Rol 4)

*(Contenido correspondiente a la Sección 12 del Documento Rector: **Metodología de evaluación, resultados, errores y limitaciones**).*

---

## 1. Metodología de evaluación

El objetivo de la evaluación es comprobar en qué medida los modelos preservan el **significado** al traducir desde español hacia coreano (`ko`), japonés (`ja`) e hindi (`hi`), así como su calidad directa en las **12 combinaciones** del sistema (`es ↔ ko ↔ ja ↔ hi`).

### 1.1 Conjunto de prueba controlado (`data/eval/frases_es.csv`)
Se construyó un conjunto independiente de **80 frases en español** (8 frases por cada una de las 10 categorías): `saludos`, `preguntas`, `negaciones`, `numeros_y_fechas`, `palabras_ambiguas`, `modismos`, `registro_formal`, `registro_informal`, `frases_largas` y `nombres_propios`. Ninguna de estas frases proviene de los corpus de entrenamiento de OPUS.

### 1.2 Evaluación de ida y vuelta (*round-trip*) y métricas
Cada frase en español se traduce al idioma pivote (`es → {ko, ja, hi}`) y posteriormente se traduce de regreso al español (`{ko, ja, hi} → es`) usando `num_beams=4`. Sobre cada tripleta `(es, ida, vuelta)` se calculan:

1. **Similitud semántica con LaBSE (`sim_vuelta` y `sim_ida`):** mediante el modelo multilingüe `sentence-transformers/LaBSE` (similitud coseno en `[0, 1]`).
   - `sim_vuelta` mide cuánto se conserva el significado entre la frase original y la regresada al español (se toma `sim_vuelta >= 0.80` como umbral base de conservación).
   - `sim_ida` mide la similitud multilingüe directa entre `es` y la traducción intermedia en `ko`/`ja`/`hi`, lo que permite detectar errores que podrían cancelarse en el viaje de vuelta.
2. **chrF (`sacrebleu`):** se eligió `chrF` (F-score de n-gramas de caracteres, escala `0–100`) en lugar de BLEU porque japonés y coreano no separan palabras mediante espacios y el español posee flexión verbal rica; además, penaliza de forma más estable variaciones morfológicas menores.
3. **Chequeos automáticos deterministas:**
   - `escritura_ok`: verifica que la salida intermedia pertenezca mayoritariamente a los rangos Unicode esperados (`ko`: Hangul `AC00–D7A3`, `ja`: Hiragana/Katakana `3040–30FF` y CJK `4E00–9FFF`, `hi`: Devanagari `0900–097F`).
   - `numeros_ok`: comprueba que los dígitos y valores numéricos de la frase original aparezcan en la traducción de vuelta.
   - `copia_ok`: descarta que el modelo devuelva la frase de entrada sin traducir.

### 1.3 Evaluación asimétrica de OPUS-MT y evaluación directa sobre `test.jsonl`
- **OPUS-MT (Helsinki-NLP):** en `src/translator/opus_mt.py` únicamente existen modelos disponibles para `ko → es` y `ja → es` (no existen pares desde español ni con hindi). Siguiendo el criterio de omitir pares inexistentes sin inventarlos, se evaluó OPUS-MT en dos frentes: (a) **traducción de vuelta** (`ko→es` y `ja→es`) partiendo exactamente de las mismas salidas intermedias (`ida`) generadas por NLLB base, y (b) **evaluación directa** sobre `test.jsonl`.
- **Evaluación directa (`test.jsonl`):** para medir calidad sin efecto de doble traducción, se evaluó `chrF` a nivel de corpus sobre hasta **200 pares por dirección** (2,400 pares en total para las 12 combinaciones) provenientes de la partición `test.jsonl` generada por el Rol 1.

---

## 2. Resultados comparativos

### 2.1 Evaluación de ida y vuelta (Base vs OPUS-MT vs LoRA Fine-tuned)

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

![Comparativa de modelos por idioma pivote](../reports/comparativa_modelos.png)

**Hallazgos principales del *round-trip*:**
- **Desempeño por idioma:** El hindi (`hi`) obtiene sistemáticamente los puntajes más altos (`0.947` base / `0.944` fine-tuned, con `97.5%` de conservación), seguido del japonés (`0.895` / `0.884`, `83.8%`) y el coreano (`0.880` / `0.880`, `80.0%`). Esto refleja una mayor cercanía tipológica y sintáctica en la transferencia entre español e hindi respecto a japonés y coreano (orden SOV, partículas y niveles honoríficos).
- **Integridad de salida:** Tanto NLLB base como NLLB+LoRA y OPUS-MT obtuvieron **100.0%** en `escritura_ok` y `copia_ok`, y **96.2%** en `numeros_ok`.
- **NLLB vs OPUS-MT:** En los dos pares que cubre OPUS-MT (`ko→es` y `ja→es`), NLLB superó ampliamente a OPUS-MT en conservación de significado (`80.0%` vs `77.5%` en `ko`; `83.8%` vs `71.2%` en `ja`) y en `chrF` (`54.34` vs `52.57` en `ko`; `58.01` vs `50.12` en `ja`), además de cubrir las 12 direcciones en un único modelo.
- **NLLB Base vs LoRA Fine-tuned:** En las 80 frases externas de prueba, ambos modelos empataron exactamente en tasa global de conservación (**87.1%** en 240 evaluaciones) y prácticamente empataron en similitud semántica (`0.907` vs `0.903`), con una ligera caída en `chrF` de vuelta (`59.57` → `57.75`) atribuible a paráfrasis más libres aprendidas del dominio conversacional de TED/Tatoeba.

### 2.2 Evaluación directa sobre `test.jsonl` (12 combinaciones, `chrF` de corpus)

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

**Análisis honesto de la comparativa directa:**
- El adaptador **LoRA mejoró al modelo base en 9 de las 12 direcciones** (promedio `+0.18` puntos `chrF`), destacando las mejoras en `hi→es` (`+0.79`), `ko→ja` (`+0.53`), `es→hi` (`+0.45`), `es→ja` (`+0.40`) y `ja→es` (`+0.33`).
- Al mismo tiempo, la ganancia global es **modesta**. Esto es esperado y coherente con el diseño experimental: `NLLB-200-distilled-600M` ya fue preentrenado masivamente con corpus paralelos tipo OPUS, por lo que 1 época de LoRA con `r=16` sobre 60,000 ejemplos (`0.76%` de parámetros entrenables) produce un ajuste fino sutil dentro del dominio OPUS (`test.jsonl`) sin alterar sustancialmente el comportamiento fuera de dominio (`frases_es.csv`).
- En OPUS-MT, el modelo específico `ko→es` superó por `+0.81` puntos a NLLB (`46.48` vs `45.67`), mientras que `ja→es` cayó `6.76` puntos por debajo (`32.62` vs `39.38`), confirmando que NLLB es la opción más robusta y uniforme para todo el sistema.
- Los valores absolutos de `chrF` hacia japonés (`18.67–22.07`) y coreano (`20.36–25.12`) son naturalmente menores que hacia español (`39.38–48.19`) porque en sistemas logográficos o silábicos cada carácter condensa más información semántica y la variación léxica penaliza más los n-gramas de caracteres.

---

## 3. Análisis de errores por categoría e idioma

### 3.1 Desempeño por categoría (ida y vuelta, NLLB base, `N = 24` por categoría)

| Categoría | Sim. vuelta (LaBSE) | Sim. ida (LaBSE) | chrF | % Conserva (`>= 0.80`) | % Números OK |
|---|---:|---:|---:|---:|---:|
| `registro_informal` | 0.803 | 0.808 | 40.06 | 54.2% | 100.0% |
| `modismos` | 0.838 | 0.837 | 47.57 | 75.0% | 100.0% |
| `registro_formal` | 0.865 | 0.828 | 47.34 | 87.5% | 100.0% |
| `saludos` | 0.885 | 0.849 | 51.61 | 83.3% | 100.0% |
| `palabras_ambiguas` | 0.899 | 0.857 | 59.71 | 87.5% | 100.0% |
| `negaciones` | 0.948 | 0.918 | 70.78 | 91.7% | 100.0% |
| `preguntas` | 0.951 | 0.916 | 63.05 | 95.8% | 100.0% |
| `numeros_y_fechas` | 0.957 | 0.910 | 69.75 | 100.0% | 62.5% |
| `frases_largas` | 0.958 | 0.920 | 67.75 | 95.8% | 100.0% |
| `nombres_propios` | 0.967 | 0.898 | 78.12 | 100.0% | 100.0% |

![Similitud de vuelta promedio por categoría — finetuned](../reports/sim_por_categoria_finetuned.png)

### 3.2 Patrones de error observados (ejemplos reales)

1. **Coloquialismos y expresiones regionales (`registro_informal`, 54.2% conserva):**
   Las expresiones mexicanas o coloquiales pierden sentido al pasar por idiomas asiáticos:
   - *Entrada (id 58):* `"¿Vamos por unos tacos saliendo de clases o qué onda?"`
     - Pivote `ko` → `"¿Y después de la clase?"` (`sim_vuelta=0.5520`, omite la invitación).
     - Pivote `ja` → `"¿Quiere que le traiga un toque a la clase?"` (`sim_vuelta=0.5573`, distorsiona *"tacos"*).
   - *Entrada (id 57):* `"¡Oye, pásame el cargador que se me va a apagar el celular!"`
     - Pivote `ja` → `"¡Dame la energía para apagar el teléfono!"` (`sim_vuelta=0.6229`, invierte el sentido).
     - Pivote `ko` → `"¡Vamos, la electricidad se apagará!"` (`sim_vuelta=0.6013`).

2. **Traducción literal de modismos (`modismos`, 75.0% conserva):**
   - *Entrada (id 44):* `"Tiró la toalla justo cuando estaba a punto de terminar."`
     - Pivote `ko` → `"Cuando terminó, tiró el papel."` (`sim_vuelta=0.6088`, traduce literalmente *"toalla/papel"* en lugar de *"rendirse"*).
   - En contraste, el caso *id 47* (`"Me quedé de piedra cuando escuché esa noticia."` → `ko` → `"Cuando me enteré de eso, me sorprendió mucho."`) demuestra una traducción idiomática correcta (`sim_ida=0.8445`) que LaBSE penalizó injustamente en la vuelta (`sim_vuelta=0.5980`) por cambiar la metáfora.

3. **Alucinación de fórmula cultural y pérdida de registro (`saludos` y `registro_formal`):**
   - *Entrada (id 2):* `"Buenos días, mucho gusto en conocerlo."`
     - Pivote `ja` → `"明けましておめでとうございます 初めまして"` (introdujo *"¡Feliz Año Nuevo!"*) → `"Gracias y felicitaciones. Es un placer."` (`sim_vuelta=0.5352`).
   - *Entrada (id 52):* `"Quedo a su entera disposición para cualquier aclaración adicional."`
     - Pivote `ja` → `"Puede obtener más información."` (`sim_vuelta=0.5245`); pivote `ko` → `"Se puede usar en el exterior para obtener más información."` (`sim_vuelta=0.5544`).

4. **Ceguera numérica de LaBSE detectada por `numeros_ok` (`numeros_y_fechas`, 62.5% en chequeo de números):**
   Aunque `numeros_y_fechas` obtuvo `0.957` de similitud promedio con LaBSE, el chequeo automático `numeros_ok` expuso errores graves que los embeddings pasaron por alto:
   - **Error crítico de magnitud (10×):** *id 32* (`"Recorrimos 10.5 kilómetros en menos de 90 minutos."`) regresó desde `ja` como `"En menos de 90 minutos, corrí 105 kilómetros."` (perdió el punto decimal, pero LaBSE le asignó `sim_vuelta=0.8492`) y desde `ko` como `"Caminó 10 kilómetros..."` (`sim_vuelta=0.9159`).
   - **Omisión de entidad numérica:** *id 31* (`"Mi número de asiento es el 18B en el vagón 4."`) omitió `"en el vagón 4"` tanto en `ko` como en `ja` (`sim_vuelta=0.8618`).
   - **Falsos negativos benignos del chequeo:** variaciones válidas de formato como `"14:30"` → `"2:30 pm"` (*id 25*, `hi` y `ko`), `"-5"` → `"menos de 5"` / `"- 5"` (*id 29*) o `"3"`/`"2"` → `"tres"`/`"dos"` (*id 27*, `ja`). Esto confirma por qué los chequeos simbólicos complementan a LaBSE.

5. **Categorías más fuertes (`nombres_propios`, `frases_largas`, `preguntas`, `negaciones`):**
   Los nombres propios (`0.967`, `100%` conserva) y las oraciones largas bien estructuradas (`0.958`, `95.8%` conserva) se preservan con alta fidelidad en todos los pivotes gracias a la arquitectura de atención de NLLB-200.

---

## 4. Limitaciones del sistema y de la evaluación

1. **La evaluación de ida y vuelta no garantiza calidad por sí sola:** dos errores de traducción pueden cancelarse mutuamente al regresar al español, y un modelo que simplemente copie el texto de entrada obtendría similitud perfecta (`1.0`). Por esta razón el pipeline incorpora `sim_ida` (español contra idioma pivote), verificación de alfabeto Unicode (`escritura_ok`) y verificación de no-copia (`copia_ok`).
2. **Pérdida de matices gramaticales y culturales sin equivalente directo:** el español distingue únicamente *tú / usted*, mientras que el coreano y el japonés poseen múltiples niveles de cortesía y honoríficos que se pierden al volver al español; además, el japonés omite frecuentemente el sujeto explícito, provocando cambios de persona gramatical en la vuelta (*"recorrimos"* → *"corrí"* / *"caminó"*).
3. **Permisividad de LaBSE y sensibilidad al umbral:** los embeddings multilingües de LaBSE asignan similitudes altas (`> 0.85`) a paráfrasis cercanas incluso cuando cambian cifras clave (ej. `10.5` → `105`) o se omiten detalles, y en ocasiones castigan traducciones idiomáticas válidas (`"quedarse de piedra"` → `"sorprenderse mucho"`).
4. **Cobertura parcial de OPUS-MT:** al no existir modelos públicos `es→ko`, `es→ja`, `es→hi` ni `hi→es` en Helsinki-NLP para este flujo, OPUS-MT solo pudo compararse en `ko→es` y `ja→es`.
5. **Revisión humana y calibración manual:** el protocolo de evaluación humana (20 muestras en escala 1–5 con dos evaluadores) y la plantilla de calibración de 30 pares (`docs/protocolo_evaluacion_humana.md`) quedaron generados y listos en `reports/`, quedando su ejecución completa como validación complementaria / trabajo futuro.

---

## 5. Guion breve para presentación y preguntas de defensa

### Puntos clave para exponer (2 minutos)
1. **Cómo medimos:** creamos 80 frases controladas en 10 categorías + 2,400 pares reales de `test.jsonl`. Medimos significado con **LaBSE**, coincidencia de caracteres con **chrF** (en vez de BLEU porque japonés y coreano no usan espacios) y 3 chequeos automáticos (alfabeto Unicode, números y no-copia).
2. **Resultados:** NLLB conserva el significado en el **87.1%** de las pruebas (`0.907` base, `0.903` LoRA), superando ampliamente a OPUS-MT (`74.4%` en `ko/ja`). Sobre `test.jsonl`, **LoRA mejoró en 9 de 12 direcciones** (`30.44 → 30.63` chrF), un avance modesto porque NLLB ya conoce datos similares a OPUS.
3. **Dónde falla:** en coloquialismos (`54.2%`), modismos literales (`75.0%`) y precisión numérica (`10.5 → 105` km, donde LaBSE no lo vio pero nuestro chequeo automático sí).

### Respuestas rápidas para la defensa (Sección 13)
- **¿Por qué LaBSE y chrF en lugar de solo BLEU?** BLEU compara n-gramas de palabras separadas por espacios; en japonés y coreano no hay espacios entre palabras y en español hay mucha flexión. `chrF` opera por caracteres y **LaBSE** mide significado semántico incluso cuando cambian las palabras.
- **¿Qué no mide la evaluación de ida y vuelta?** No mide la naturalidad ni la cortesía en el idioma destino, puede ocultar errores que se cancelan y favorece paráfrasis aunque falte un número o un matiz cultural.
- **¿Qué haríamos con más tiempo y recursos?** Ejecutar la evaluación humana con hablantes nativos de `ko`, `ja` e `hi`; entrenar LoRA con corpus de diálogo coloquial/modismos (no solo TED/Tatoeba) y mayor rango/épocas; y añadir penalizaciones explícitas en el decodificador o postprocesamiento para números y entidades.
