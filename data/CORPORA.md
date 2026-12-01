
# Inventario de corpus paralelos

## 1. Objetivo

Documentar los corpus paralelos disponibles para entrenar y evaluar el traductor multilingüe entre español (es), coreano (ko), japonés (ja) e hindi (hi).

Los conteos registrados inicialmente corresponden a cifras consultadas en OPUS y son preliminares. Deberán verificarse mediante la descarga de los archivos Moses y el conteo de líneas de ambos idiomas.

## 2. Corpus identificados

| Corpus | Versión | Par lingüístico | Pares reportados (aprox.) | Enlace de descarga | Estado |
|---|---|---|---:|---|---|
| TED2020 | v1 | es-ko | 357,000 | [Moses es-ko](https://object.pouta.csc.fi/OPUS-TED2020/v1/moses/es-ko.txt.zip) | Seleccionado |
| TED2020 | v1 | es-ja | 367,000 | [Moses es-ja](https://object.pouta.csc.fi/OPUS-TED2020/v1/moses/es-ja.txt.zip) | Seleccionado |
| TED2020 | v1 | es-hi | 46,000 | [Moses es-hi](https://object.pouta.csc.fi/OPUS-TED2020/v1/moses/es-hi.txt.zip) | Seleccionado |
| QED | v2.0a | es-ko | 355,000 | Pendiente de verificar | Opcional |
| QED | v2.0a | es-ja | 344,000 | Pendiente de verificar | Opcional |
| QED | v2.0a | es-hi | 7,600 | Pendiente de verificar | Seleccionado como complemento |
| Tatoeba | v2026-07-08 | es-ko | 957 | Pendiente de verificar | Referencia / mini-test |
| Tatoeba | v2026-07-08 | es-ja | 35,000 | Pendiente de verificar | Complemento por revisar |
| Tatoeba | v2026-07-08 | es-hi | 34 | No aplica | Descartado por volumen |
| WikiMatrix | v1 | es-hi | 76,000 | Pendiente de verificar | Candidato sujeto a revisión |
| OpenSubtitles | v2024 | es-hi | 2,000,000 | Pendiente de verificar | No seleccionado inicialmente |

## 3. Selección preliminar

### Corpus principales

- **TED2020:** corpus principal para los pares es-ko, es-ja y es-hi.
- **QED:** complemento para es-hi, debido a la menor disponibilidad de datos en este par.

### Corpus complementarios

- **Tatoeba:** posible complemento para es-ja. Para es-ko se conserva únicamente como referencia debido a su volumen reducido.
- **WikiMatrix:** candidato para ampliar es-hi. Su incorporación dependerá de una revisión de calidad de las alineaciones.

### Corpus no seleccionados inicialmente

- **OpenSubtitles:** no se incorporará en la primera etapa debido al posible ruido y a las diferencias de dominio del corpus.
- **Tatoeba es-hi:** descartado por su volumen insuficiente.

## 4. Consideraciones sobre los conteos

Los números de la tabla son estimaciones preliminares obtenidas de la información consultada en OPUS. No representan todavía el número definitivo de pares útiles para entrenamiento.

Para verificar los conteos se deberá:

1. Descargar los archivos Moses correspondientes a cada corpus y par lingüístico.
2. Contar las líneas de los archivos de origen y destino.
3. Comprobar que ambos archivos tengan el mismo número de líneas.
4. Identificar archivos incompletos, líneas vacías y posibles problemas de alineación.
5. Detectar y eliminar duplicados durante la etapa de limpieza.
6. Registrar el número final de pares válidos después del procesamiento.

El conteo de líneas verificadas no debe confundirse con el conteo de pares únicos y limpios.

## 5. Criterios de calidad

Los corpus seleccionados deberán pasar por una revisión técnica y lingüística automatizada que contemple:

- Integridad y alineación de los archivos.
- Detección de líneas vacías y duplicadas.
- Detección de posibles pares idénticos entre origen y destino.
- Verificación de caracteres y alfabetos esperados para cada idioma.
- Detección de posibles errores de segmentación.
- Revisión de correspondencia semántica mediante herramientas multilingües.
- Revisión humana de muestras cuando sea posible.

La validación automática no garantiza que una traducción sea correcta. Los casos sospechosos deberán marcarse para revisión y no eliminarse automáticamente sin evaluación.

## 6. Estado de verificación

| Corpus | Par | Conteo OPUS | Conteo descargado | Conteo limpio |
|---|---|---:|---:|---:|
| TED2020 | es-ko | 357,000 | Pendiente | Pendiente |
| TED2020 | es-ja | 367,000 | Pendiente | Pendiente |
| TED2020 | es-hi | 46,000 | Pendiente | Pendiente |
| QED | es-hi | 7,600 | Pendiente | Pendiente |
| Tatoeba | es-ja | 35,000 | Pendiente | Pendiente |
| WikiMatrix | es-hi | 76,000 | Pendiente | Pendiente |

## 7. Fuentes

- OPUS: https://opus.nlpl.eu/
- TED2020: https://opus.nlpl.eu/TED2020/
- QED: https://opus.nlpl.eu/QED/
- Tatoeba: https://opus.nlpl.eu/Tatoeba/
- WikiMatrix: https://opus.nlpl.eu/WikiMatrix/
- OpenSubtitles: https://opus.nlpl.eu/OpenSubtitles/

## 8. Pendientes

- [ ] Verificar los conteos reales mediante archivos Moses.
- [ ] Confirmar las versiones y enlaces de descarga.
- [ ] Revisar muestras de calidad de cada par lingüístico.
- [ ] Determinar si se incorpora WikiMatrix para es-hi.
- [ ] Registrar conteos después de la limpieza.
- [ ] Actualizar este documento con los resultados definitivos.

---

**Responsable:** Rol 1 – Datos  
**Proyecto:** Traductor multilingüe español, coreano, japonés e hindi  
**Última actualización:** 30 de noviembre de 2026
