# Bitácora del Rol 3 — Entrenamiento y Fine-tuning

## 1. Objetivo

Realizar el ajuste fino del modelo NLLB-200-distilled-600M mediante LoRA para la traducción automática entre español, coreano, japonés e hindi, considerando las 12 direcciones posibles de traducción.

## 2. Configuración del entorno

- Rama de trabajo: `rol3-entrenamiento`.
- Entorno de desarrollo: Visual Studio Code.
- Entorno de entrenamiento: Google Colab.
- GPU: NVIDIA Tesla T4.
- Almacenamiento: Google Drive.
- Lenguaje: Python.
- Bibliotecas: PyTorch, Transformers, Datasets, PEFT, Accelerate, SentencePiece y SacreBLEU.
- Modelo base: `facebook/nllb-200-distilled-600M`.

## 3. Preparación de los datos

Se utilizaron los datos procesados y entregados por el Rol 1 mediante Google Drive.

El conjunto original de entrenamiento contiene 2,367,014 registros, distribuidos en las 12 combinaciones de idiomas.

### Distribución por corpus

| Corpus | Registros |
|---|---:|
| TED2020 | 1,490,884 |
| TED2020_pivot | 803,464 |
| Tatoeba | 67,138 |
| QED | 5,528 |
| Total | 2,367,014 |

Se identificó un desbalance entre las combinaciones de idiomas, especialmente en aquellas que incluyen hindi.

Para solucionar este problema en los experimentos se utilizó muestreo aleatorio de reservorio con semilla 42.

### Subconjuntos generados

| Archivo | Registros por combinación | Total |
|---|---:|---:|
| train_toy.jsonl | 20 | 240 |
| train_small.jsonl | 1000 | 12000 |
| train_medium.jsonl | 5000 | 60000 |
| val_balanced.jsonl | 100 | 1200 |

Los archivos originales del Rol 1 no fueron modificados.

## 4. Verificación de fuga de datos

Se realizó una comprobación mediante el campo `pivot_id`, utilizando el subconjunto Medium y las particiones originales de validación y prueba.

| Comparación | IDs compartidos |
|---|---:|
| Train vs. Val | 0 |
| Train vs. Test | 0 |
| Val vs. Test | 0 |

No se detectaron identificadores compartidos entre los conjuntos analizados. Esta comprobación no descarta posibles duplicados textuales con identificadores diferentes.

## 5. Implementación del entrenamiento

Se desarrolló el archivo:

`src/training/finetune_lora.py`

El script permite:

- Cargar el modelo NLLB.
- Configurar el adaptador LoRA mediante PEFT.
- Leer archivos JSONL.
- Tokenizar textos según el idioma de origen y destino.
- Ejecutar el entrenamiento mediante Seq2SeqTrainer.
- Configurar hiperparámetros mediante argumentos.
- Guardar el adaptador y el historial de entrenamiento.
- Registrar las métricas y duración de los experimentos.

## 6. Configuración LoRA

| Parámetro | Valor |
|---|---|
| Rank | 16 |
| Alpha | 32 |
| Dropout | 0.05 |
| Learning rate inicial | 0.0001 |
| Batch size | 4 |
| Gradient accumulation | 4 |
| Batch efectivo | 16 |
| Max length | 96 |
| Precisión | FP16 |
| Semilla | 42 |
| Target modules | q_proj, k_proj, v_proj, out_proj |

### Parámetros del modelo

- Parámetros totales: 619,792,384.
- Parámetros entrenables: 4,718,592.
- Porcentaje entrenable: 0.7613%.

## 7. Entrenamiento de prueba

Se realizó una prueba técnica utilizando 240 registros de entrenamiento, 120 registros de validación y 20 pasos de optimización.

Resultados:

- Training loss: 11.66.
- Validation loss: 2.788060.
- Duración: 27.41 segundos.

El adaptador fue guardado y posteriormente cargado sobre el modelo base.

Se realizaron traducciones de español a coreano, japonés e hindi, verificando que el modelo generara resultados coherentes.

## 8. Experimentos formales

Se realizaron dos entrenamientos independientes a partir del mismo modelo base, manteniendo los hiperparámetros y cambiando el tamaño del conjunto de entrenamiento.

| Indicador | Small | Medium |
|---|---:|---:|
| Registros de entrenamiento | 12000 | 60000 |
| Registros de validación | 1200 | 1200 |
| Épocas | 1 | 1 |
| Pasos de optimización | 750 | 3750 |
| Training loss | 10.562947 | 10.275671 |
| Validation loss | 2.452628 | 2.419892 |
| Duración (segundos) | 610.516152 | 2789.742835 |

Ambos experimentos finalizaron correctamente.

El experimento Medium obtuvo una pérdida de validación aproximadamente 1.33% menor respecto al experimento Small.

## 9. Evaluación mediante chrF

Se seleccionaron 120 ejemplos de validación, distribuidos en 10 ejemplos por cada dirección de traducción.

Se compararon NLLB base, LoRA Small y LoRA Medium utilizando los mismos textos y parámetros de generación.

### Resultados generales

| Modelo | chrF |
|---|---:|
| NLLB Base | 35.600688 |
| LoRA Small | 35.615068 |
| LoRA Medium | 35.619889 |

### Resultados por combinación

| Combinación | Base | Small | Medium |
|---|---:|---:|---:|
| es → hi | 38.1571 | 36.3654 | 36.0491 |
| es → ja | 20.0160 | 20.7944 | 19.5882 |
| es → ko | 26.7544 | 27.6464 | 27.5553 |
| hi → es | 52.5298 | 53.1266 | 53.1789 |
| hi → ja | 20.2566 | 24.0959 | 23.9384 |
| hi → ko | 22.2611 | 22.5004 | 23.5343 |
| ja → es | 43.2741 | 44.2309 | 45.2666 |
| ja → hi | 24.4828 | 25.4484 | 25.7411 |
| ja → ko | 21.7360 | 20.9174 | 19.6895 |
| ko → es | 46.1078 | 44.1838 | 45.0839 |
| ko → hi | 37.7685 | 38.6087 | 37.9966 |
| ko → ja | 20.5074 | 20.0178 | 17.6263 |

## 10. Selección del adaptador final

Se seleccionó LoRA Medium debido a que obtuvo la menor pérdida de validación y la mayor puntuación general chrF entre los modelos evaluados.

La mejora respecto al modelo base fue de 0.019201 puntos chrF.

El modelo Medium obtuvo mejores resultados que NLLB base en siete combinaciones y resultados inferiores en cinco.

La mejora general es marginal y no se ha demostrado que sea estadísticamente significativa.

## 11. Adaptador definitivo

El adaptador se guardó en Google Drive en:

`Traductor/Rol3/checkpoints/adaptador_final/`

Archivos:

- adapter_config.json
- adapter_model.safetensors
- tokenizer_config.json
- tokenizer.json
- README.md

El archivo de pesos del adaptador tiene un tamaño aproximado de 18.04 MiB.

Se verificó mediante SHA-256 que la configuración y los pesos del adaptador final son idénticos a los del experimento Medium.

## 12. Evidencias generadas

Las evidencias se encuentran en:

`Traductor/Rol3/entrega_rol3/`

Archivos:

- comparacion_lora.csv
- comparacion_chrf.csv
- traducciones_comparadas.csv
- training_loss_comparacion.png
- validation_loss_comparacion.png

## 13. Incidencias y advertencias

Durante el desarrollo se presentaron las siguientes situaciones:

- Los datos compartidos inicialmente no aparecían en Mi unidad de Google Drive. Se solucionó agregando un acceso directo a la carpeta compartida.
- Se detectó desbalance entre los idiomas. Se generaron subconjuntos balanceados.
- Hugging Face mostró advertencias por solicitudes sin autenticación.
- PEFT mostró una advertencia de incompatibilidad con torchao, sin impedir el entrenamiento.
- Transformers mostró advertencias relacionadas con max_length y max_new_tokens durante la generación.

Ninguna de estas advertencias impidió completar los experimentos.

## 14. Conclusiones

Se completó el entrenamiento de NLLB mediante LoRA utilizando datos multilingües balanceados.

Se realizaron una prueba técnica y dos experimentos formales, se compararon sus pérdidas y se evaluaron sus traducciones mediante chrF.

El adaptador Medium fue seleccionado como candidato final para su integración con el motor del Rol 2 y su evaluación independiente por parte del Rol 4.

Los resultados muestran que LoRA permite ajustar el modelo entrenando menos del 1% de sus parámetros, aunque la mejora general de calidad observada fue marginal.

## 15. Entrega

El código de entrenamiento y la bitácora se mantienen en la rama `rol3-entrenamiento`.

El adaptador definitivo, las métricas y las gráficas se encuentran almacenados en Google Drive.

Queda pendiente compartir los entregables con los Roles 2 y 4 para realizar la integración y evaluación final del proyecto.