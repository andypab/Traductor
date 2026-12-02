
# Inventario de corpus OPUS

## 1. Objetivo

Registrar los corpus paralelos disponibles para los pares de idiomas español-coreano (es-ko), español-japonés (es-ja) y español-hindi (es-hi), que se utilizarán en el proyecto de traducción multilingüe.

Los conteos se obtuvieron mediante consultas a la API de OPUS, utilizando el preprocesamiento Moses.

## 2. Corpus consultados y selección preliminar

| Corpus | Versión | Par de idiomas | Pares alineados (OPUS) | Decisión | Enlace Moses |
|---|---|---|---:|---|---|
| TED2020 | v1 | es-ko | 396,297 | Base | https://object.pouta.csc.fi/OPUS-TED2020/v1/moses/es-ko.txt.zip |
| TED2020 | v1 | es-ja | 364,477 | Base | https://object.pouta.csc.fi/OPUS-TED2020/v1/moses/es-ja.txt.zip |
| TED2020 | v1 | es-hi | 46,600 | Base | https://object.pouta.csc.fi/OPUS-TED2020/v1/moses/es-hi.txt.zip |
| QED | v2.0a | es-hi | 7,634 | Complemento opcional | [Agregar enlace] |
| Tatoeba | v2026-07-08 | es-ja | 35,443 | Complemento | [Agregar enlace] |
| WikiMatrix | v1 | es-hi | 71,867 | Candidato para ampliar datos | [Agregar enlace] |

## 3. Información adicional de los registros OPUS

Los siguientes datos corresponden a los campos `source_tokens`, `target_tokens` e `id` devueltos por la API.

| Corpus | Par | Tokens en español | Tokens en idioma destino | ID OPUS |
|---|---|---:|---:|---:|
| TED2020 | es-ko | 6,521,022 | 4,626,347 | 446343 |
| TED2020 | es-ja | 6,005,356 | 1,247,659 | 446338 |
| TED2020 | es-hi | 722,749 | 822,996 | 446327 |
| QED | es-hi | 228,791 | 1,156,365 | 336543 |
| Tatoeba | es-ja | 233,168 | 35,555 | 709765 |
| WikiMatrix | es-hi | 982,075 | 1,083,891 | 559604 |

## 4. Decisiones preliminares

- **TED2020:** se selecciona como corpus base para los tres pares de idiomas debido a su disponibilidad de datos y a que permite trabajar con una fuente común.
- **QED es-hi:** se conserva como complemento opcional. Su volumen es reducido, por lo que su incorporación dependerá de la calidad de los datos.
- **Tatoeba es-ja:** se conserva como complemento para ampliar los ejemplos en japonés.
- **WikiMatrix es-hi:** se considera candidato para ampliar el conjunto de hindi. Su incorporación dependerá de la calidad de sus alineaciones y de los resultados de limpieza.

## 5. Consideraciones sobre los conteos

- `alignment_pairs` representa la cantidad de pares alineados reportados por OPUS.
- Estos conteos no garantizan que todos los pares sean únicos, correctos o útiles para el entrenamiento.
- No se deben sumar directamente los conteos de distintos corpus, ya que pueden existir duplicados.
- La cantidad real de pares disponibles se comprobará después de descargar los archivos Moses.
- Se verificará que los archivos de origen y destino tengan el mismo número de líneas.
- Posteriormente se eliminarán duplicados, segmentos vacíos, pares idénticos y ejemplos que no cumplan los criterios de limpieza.
- Los corpus complementarios se incorporarán únicamente si aportan datos útiles después de la limpieza.

## 6. Estado de la actividad

| Actividad | Estado |
|---|---|
| Consulta de TED2020 es-ko | Completada |
| Consulta de TED2020 es-ja | Completada |
| Consulta de TED2020 es-hi | Completada |
| Consulta de QED es-hi | Completada |
| Consulta de Tatoeba es-ja | Completada |
| Consulta de WikiMatrix es-hi | Completada |
| Registro de conteos OPUS | Completado |
| Completar enlaces Moses pendientes | Pendiente |
| Descargar archivos Moses | Pendiente (Día 2) |
| Verificar conteo real de líneas | Pendiente (Día 2) |
| Limpieza y deduplicación | Pendiente (Día 3) |

## 7. Fuente

OPUS - Open Parallel Corpus:
https://opus.nlpl.eu/

API utilizada:
https://opus.nlpl.eu/opusapi/

**Nota:** Este inventario contiene los conteos reportados por OPUS al momento de la consulta (30 de noviembre de 2026). Las cantidades finales del proyecto se determinarán después de la descarga, validación, limpieza y deduplicación de los archivos.
