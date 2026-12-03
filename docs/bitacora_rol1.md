
# Bitácora de trabajo — Rol 1: Datos

**Proyecto:** Traductor multilingüe español-coreano-japonés-hindi  
**Responsable:** Rol 1 — Datos

---

# Día 1 — Investigación y selección de corpus

## Objetivo
Identificar y consultar corpus paralelos disponibles en OPUS para los pares de idiomas español-coreano (es-ko), español-japonés (es-ja) y español-hindi (es-hi), con el fin de determinar las fuentes de datos para el proyecto.

## Actividades realizadas

1. Se obtuvo acceso al repositorio del proyecto y se clonó localmente en el equipo.
2. Se creó la rama de trabajo `rol1-datos`.
3. Se estableció la estructura inicial de carpetas:
   - `data/raw/`
   - `data/processed/`
   - `src/data/`
   - `docs/`
4. Se creó el inventario inicial de corpus en `data/CORPORA.md`.
5. Se consultó la API de OPUS para verificar disponibilidad, versiones, enlaces y cantidades de pares alineados.
6. Se compararon diferentes fuentes de datos para seleccionar los corpus candidatos.

## Corpus identificados

| Corpus | Versión | Par | Pares alineados reportados |
|---|---|---|---:|
| TED2020 | v1 | es-ko | 396,297 |
| TED2020 | v1 | es-ja | 364,477 |
| TED2020 | v1 | es-hi | 46,600 |
| QED | v2.0a | es-hi | 7,634 |
| Tatoeba | v2026-07-08 | es-ja | 35,443 |
| WikiMatrix | v1 | es-hi | 71,867 |

## Decisiones tomadas

- TED2020 se seleccionó como corpus base para los tres pares de idiomas.
- QED es-hi se conservó como complemento opcional.
- Tatoeba es-ja se seleccionó como complemento.
- WikiMatrix es-hi se conservó como candidato para ampliar los datos de hindi, sujeto a revisión de calidad.

## Resultados

Se verificaron seis registros de corpus mediante la API de OPUS. Se documentaron las versiones, cantidades reportadas y enlaces de descarga en `data/CORPORA.md`.

Los conteos corresponden a pares alineados reportados por OPUS y no representan necesariamente datos únicos o limpios.

**Estado del día:** Completado.

---

# Día 2 — Descarga y verificación de corpus

## Objetivo

Descargar los corpus seleccionados en formato Moses, organizarlos dentro del repositorio y verificar que los archivos paralelos de español y del idioma destino conservaran la misma cantidad de líneas.

## Actividades realizadas

1. Se creó la estructura de carpetas para almacenar los corpus originales en `data/raw/`.
2. Se desarrolló el script `src/data/download_opus.py` para automatizar la descarga y extracción de los archivos ZIP.
3. Se resolvió un problema de certificados SSL de Python en macOS mediante la instalación de los certificados correspondientes.
4. Se descargaron y extrajeron los seis corpus seleccionados.
5. Se verificó la presencia de los archivos paralelos de español y del idioma destino.
6. Se desarrolló el script `src/data/check_downloads.py` para contar las líneas de cada archivo y comparar los pares.
7. Se midió el espacio ocupado por los archivos descargados mediante `du -sh data/raw`.

## Corpus descargados y verificados

| Corpus | Versión | Par | Líneas en español | Líneas destino | Resultado |
|---|---|---|---:|---:|---|
| TED2020 | v1 | es-ko | 396,297 | 396,297 | Correcto |
| TED2020 | v1 | es-ja | 364,477 | 364,477 | Correcto |
| TED2020 | v1 | es-hi | 46,600 | 46,600 | Correcto |
| QED | v2.0a | es-hi | 7,634 | 7,634 | Correcto |
| Tatoeba | v2026-07-08 | es-ja | 35,443 | 35,443 | Correcto |
| WikiMatrix | v1 | es-hi | 71,867 | 71,867 | Correcto |
| **Total** | | | **922,318** | **922,318** | **6/6 correctos** |

## Resultados de la verificación

- Los seis corpus se descargaron y descomprimieron correctamente.
- Todos los conjuntos cuentan con sus respectivos archivos de origen y destino.
- Los seis pares presentan exactamente la misma cantidad de líneas en español y en el idioma destino.
- No se detectaron diferencias de alineación en esta verificación.
- La suma de los pares alineados descargados es de 922,318.
- El tamaño total de `data/raw/`, incluyendo los archivos ZIP y los archivos extraídos, es de aproximadamente 307 MB.

La coincidencia en el número de líneas confirma que los archivos mantienen su correspondencia posicional. Sin embargo, todavía no garantiza que todos los pares sean traducciones correctas, únicos o de buena calidad.

## Archivos y scripts generados

- `src/data/download_opus.py`: automatiza la descarga y extracción de los corpus.
- `src/data/check_downloads.py`: verifica la existencia de los archivos paralelos y compara sus cantidades de líneas.
- `data/raw/`: contiene los ZIP originales y los archivos extraídos de los seis corpus.

## Pendientes

- Registrar y respaldar los archivos en el almacenamiento compartido del proyecto.
- Realizar limpieza de segmentos vacíos, duplicados y pares inválidos.
- Verificar la calidad lingüística y los alfabetos correspondientes.
- Preparar los conjuntos de entrenamiento, validación y prueba.

**Estado del día:** Descargas y verificación de alineación completadas.

---

---

# Día 3 — Limpieza, auditoría y preparación del dataset multilingüe

## Objetivo

Limpiar y validar los corpus paralelos descargados, evaluar su calidad estructural y semántica, construir pares sintéticos para ampliar las direcciones de traducción y preparar un conjunto multilingüe dividido en entrenamiento, validación y prueba.

## Actividades realizadas

### 1. Limpieza de los corpus originales

1. Se desarrolló el proceso de limpieza de los datos paralelos, consolidando los registros de los seis corpus descargados.
2. Se identificaron y trataron segmentos vacíos, pares inválidos, duplicados y registros que no cumplían con los criterios estructurales establecidos.
3. Se verificó que los segmentos de origen y destino conservaran su correspondencia.
4. Se generó el archivo `data/processed/cleaned.jsonl`, con un total de **868,068 registros**.

### Resultados de la limpieza

| Corpus | Pares limpios |
|---|---:|
| TED2020 | 760,737 |
| QED | 2,819 |
| Tatoeba | 34,266 |
| WikiMatrix | 70,246 |
| **Total** | **868,068** |

Considerando los 922,318 pares descargados originalmente, se conservaron 868,068 registros después del proceso de limpieza, lo que representa una reducción de 54,250 registros.

### 2. Verificación estructural y auditoría de calidad

Se realizaron verificaciones adicionales para evaluar la integridad de los datos y detectar posibles problemas de calidad.

- Se comprobó la integridad estructural de los 868,068 registros.
- Se realizó una auditoría de repeticiones para identificar posibles duplicados.
- Se utilizó el modelo multilingüe LaBSE para calcular similitudes semánticas mediante similitud coseno.
- Se analizaron muestras de los corpus originales para identificar pares con menor similitud.
- Se realizó una revisión manual de 120 pares problemáticos de los corpus originales.

La revisión manual permitió identificar diferencias entre las fuentes. Tatoeba y TED2020 presentaron resultados favorables en los pares examinados, mientras que WikiMatrix es-hi mostró problemas importantes: los 20 registros seleccionados para revisión fueron clasificados como desalineados.

Por esta razón, se decidió dejar WikiMatrix es-hi fuera del conjunto principal de entrenamiento, manteniéndolo como una fuente descartada provisionalmente por los problemas detectados en la muestra revisada.

### 3. Construcción de pares sintéticos mediante pivote

Para ampliar las posibilidades de traducción entre los idiomas del proyecto, se utilizó TED2020 como corpus de referencia para construir pares sintéticos entre coreano, japonés e hindi.

El procedimiento consistió en agrupar las traducciones que compartían un mismo segmento en español y utilizarlo como punto de conexión para generar correspondencias directas entre los otros idiomas. Se conservaron los grupos que contaban con una única traducción por idioma, evitando ambigüedades en la construcción de los pares.

Se generaron **820,098 pares sintéticos**, distribuidos en seis direcciones:

| Dirección | Pares generados |
|---|---:|
| Coreano → Japonés | 328,311 |
| Japonés → Coreano | 328,311 |
| Coreano → Hindi | 42,332 |
| Hindi → Coreano | 42,332 |
| Japonés → Hindi | 39,406 |
| Hindi → Japonés | 39,406 |
| **Total** | **820,098** |

Los registros se guardaron en `data/processed/pivot_pairs.jsonl` y se identificaron mediante un campo `pivot_id`, que permite relacionar los pares derivados de un mismo segmento original.

Posteriormente, se verificó la estructura de los registros, la presencia de las seis direcciones y la ausencia de pares duplicados.

### 4. Auditoría semántica de los pares sintéticos

Para evaluar la coherencia de los pares generados mediante pivote, se utilizó nuevamente LaBSE. Se analizaron 200 pares aleatorios por cada dirección, para un total de 1,200 registros.

Los resultados mostraron diferencias entre las direcciones de traducción. Hindi-coreano y coreano-hindi presentaron los promedios de similitud más altos, con 0.7590 y 0.7532, respectivamente. Por otra parte, hindi-japonés y japonés-hindi obtuvieron promedios de 0.6704 y 0.6764.

Como complemento, se seleccionaron los 20 pares con menor similitud de cada dirección para realizar una revisión manual conjunta de 120 registros.

Los resultados fueron:

| Evaluación | Registros |
|---|---:|
| Correctos | 52 |
| Parcialmente correctos | 53 |
| Desalineados | 15 |
| **Total** | **120** |

La revisión permitió identificar diferencias de calidad entre las direcciones. Hindi-coreano presentó resultados favorables, mientras que japonés-coreano e hindi-japonés mostraron más casos problemáticos en los registros examinados.

Es importante señalar que los 120 pares corresponden a los registros con menor similitud de cada dirección, por lo que no representan una muestra estadísticamente representativa de los 820,098 pares sintéticos. Asimismo, los resultados de LaBSE se utilizaron como herramienta de diagnóstico y no como criterio automático de eliminación, ya que una puntuación baja no implica necesariamente que una traducción sea incorrecta.

### 5. Integración del dataset multilingüe

Después de generar los pares sintéticos, se integraron con los pares originales de traducción para construir un conjunto multilingüe que contempla las 12 direcciones posibles entre español, hindi, japonés y coreano.

El archivo generado fue `data/processed/multilingual_pre_split.jsonl`, con un total de **2,415,742 registros**.

Se realizó una auditoría de duplicados exactos utilizando la combinación de texto de origen, texto de destino e idiomas correspondientes. No se encontraron duplicados bajo estos criterios.

### 6. División del dataset

Finalmente, se dividió el conjunto multilingüe en tres particiones: entrenamiento, validación y prueba.

La división se realizó utilizando el identificador `pivot_id` para mantener agrupados los registros relacionados y evitar que pares derivados de un mismo segmento aparecieran en diferentes particiones.

| Partición | Registros | Porcentaje |
|---|---:|---:|
| Entrenamiento | 2,367,014 | 97.98% |
| Validación | 24,350 | 1.01% |
| Prueba | 24,378 | 1.01% |
| **Total** | **2,415,742** | **100%** |

Se verificó que:

- Las tres particiones contaran con las 12 direcciones de traducción.
- No existieran campos de idioma faltantes.
- Los registros de las tres particiones sumaran el total del dataset integrado.
- No hubiera intersecciones de `pivot_id` entre entrenamiento, validación y prueba.

Esta última comprobación permitió confirmar que la división evita la fuga de información (*data leakage*) entre las particiones.

## Archivos y scripts generados

**Archivos principales:**

- `data/processed/cleaned.jsonl`: corpus originales después de la limpieza.
- `data/processed/audit_repetitions.csv`: resultados de la auditoría de repeticiones.
- `data/processed/audit_labse.csv`: resultados de similitud semántica de los corpus originales.
- `data/processed/manual_review_labse.csv`: revisión manual de pares originales.
- `data/processed/pivot_pairs.jsonl`: pares sintéticos generados mediante pivote.
- `data/processed/pivot_audit.txt`: resultados de la auditoría estructural del pivote.
- `data/processed/pivot_labse_audit.csv`: resultados de LaBSE para los pares sintéticos.
- `data/processed/manual_review_pivot_labse.csv`: revisión manual de los 120 pares sintéticos.
- `data/processed/multilingual_pre_split.jsonl`: conjunto multilingüe integrado.
- `data/processed/train.jsonl`: partición de entrenamiento.
- `data/processed/val.jsonl`: partición de validación.
- `data/processed/test.jsonl`: partición de prueba.

## Resultados generales

Se completó la limpieza, auditoría, integración y preparación del conjunto multilingüe. El dataset final contiene 2,415,742 registros distribuidos en 12 direcciones de traducción, con particiones verificadas y sin intersecciones de identificadores de pivote.

**Estado del día:** Completado.

python - <<'PY'
from pathlib import Path

ruta = Path("docs/bitacora_rol1.md")
contenido = ruta.read_text(encoding="utf-8")

contenido = contenido.replace(
    "| Día 3 | Limpieza y preparación de datos | Pendiente |",
    "| Día 3 | Limpieza y preparación de datos | Completado |"
)

contenido = contenido.replace(
    "| Día 2 | Descarga y verificación de corpus | Completado |\n| Día 3 | Limpieza y preparación de datos | Completado |",
    "| Día 2 | Descarga y verificación de corpus | Completado |\n"
    "| Día 3 | Limpieza y preparación de datos | Completado |\n"
    "| Día 4 | Entrega y documentación del dataset | En proceso |"
)

seccion = """

# Día 4. Entrega y documentación del dataset

## 1. Generación de estadísticas

Se desarrolló el script `src/data/pivote/generate_data_stats.py` para analizar las particiones de entrenamiento, validación y prueba del conjunto multilingüe.

El análisis confirmó un total de **2,415,742 registros**, distribuidos en las 12 direcciones de traducción.

Se generó el archivo `data/DATA_STATS.md`, que contiene:

- Distribución de registros por dirección y partición.
- Longitud promedio de origen y destino por dirección.
- Diez ejemplos de traducción por cada dirección, para un total de 120 ejemplos.

Las longitudes se estimaron contando segmentos separados por espacios. Esta medida no equivale necesariamente al número de palabras lingüísticas en japonés y coreano.

## 2. Entrega de los datos

Se subieron las tres particiones finales a una carpeta compartida de Google Drive:

- `train.jsonl`: conjunto de entrenamiento (aproximadamente 879 MB).
- `val.jsonl`: conjunto de validación (aproximadamente 9.1 MB).
- `test.jsonl`: conjunto de prueba (aproximadamente 9.0 MB).

**Carpeta compartida:** https://drive.google.com/drive/folders/1gfL7Wocl9nkHaA4j0jDf4zN67W85gzmy

La carpeta está destinada a facilitar el acceso del equipo a los datos necesarios para el entrenamiento y la evaluación del traductor.

## 3. Configuración de acceso

Se creó el archivo `config.yaml` en la raíz del repositorio para documentar las rutas locales de las particiones y la ubicación del dataset en Google Drive.

Las rutas locales registradas son:

- `data/processed/train.jsonl`
- `data/processed/val.jsonl`
- `data/processed/test.jsonl`

También se registraron el proveedor de almacenamiento, el identificador de la carpeta compartida y los nombres de los archivos.

La configuración documenta la ubicación de los archivos, pero cada integrante debe descargar o sincronizar las particiones en su entorno local para utilizar las rutas indicadas.

## 4. Archivos generados

- `src/data/pivote/generate_data_stats.py`: script de generación de estadísticas.
- `data/DATA_STATS.md`: reporte estadístico del dataset.
- `config.yaml`: configuración de rutas y almacenamiento.

## Resultados del día

Se completó la preparación de los entregables de datos para el equipo. Las tres particiones fueron subidas a Google Drive y se generó la documentación estadística correspondiente.

**Estado de preparación del Día 4:** Completado.

**Pendiente de cierre:** integrar los cambios mediante Pull Request hacia la rama `main`.
"""

contenido = contenido.rstrip() + seccion + "\n"
ruta.write_text(contenido, encoding="utf-8")

print("Bitácora actualizada correctamente.")
PY

# Resumen del avance

| Día | Actividad principal | Estado |
|---|---|---|
| Día 1 | Investigación y selección de corpus OPUS | Completado |
| Día 2 | Descarga y verificación de corpus | Completado |
| Día 3 | Limpieza y preparación de datos | Pendiente |
