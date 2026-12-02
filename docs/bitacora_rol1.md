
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
| **Total** | | | **922,251** | **922,251** | **6/6 correctos** |

## Resultados de la verificación

- Los seis corpus se descargaron y descomprimieron correctamente.
- Todos los conjuntos cuentan con sus respectivos archivos de origen y destino.
- Los seis pares presentan exactamente la misma cantidad de líneas en español y en el idioma destino.
- No se detectaron diferencias de alineación en esta verificación.
- La suma de los pares alineados descargados es de 922,251.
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

# Resumen del avance

| Día | Actividad principal | Estado |
|---|---|---|
| Día 1 | Investigación y selección de corpus OPUS | Completado |
| Día 2 | Descarga y verificación de corpus | Completado |
| Día 3 | Limpieza y preparación de datos | Pendiente |
