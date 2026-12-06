# Bitácora Rol 2: Motor de traducción

## Motor NLLB-200

Se implementó la clase NLLBTranslator utilizando el modelo
facebook/nllb-200-distilled-600M.

## Configuración

- Framework: Transformers
- Modelo: NLLB-200 distilled 600M
- Entorno de ejecución: Google Colab
- GPU: Tesla T4
- Framework de aprendizaje: PyTorch

## Pruebas realizadas

1. Importación de la clase NLLBTranslator.
2. Carga del modelo en GPU.
3. Traducción individual.
4. Traducción por lotes.
5. Validación de las 12 direcciones de traducción.
6. Rechazo de textos vacíos.
7. Validación de idiomas no compatibles.
8. Validación de listas con textos vacíos.
9. Procesamiento de textos largos mediante truncation.

## Resultados

Las pruebas técnicas realizadas generaron resultados satisfactorios.
La calidad lingüística todavía requiere una evaluación específica.

## Pendientes

- Integración del adaptador LoRA.
- Backend alternativo OPUS-MT.
- Interfaz CLI.
- Interfaz Gradio.
- Pruebas automatizadas.

## Backend alternativo OPUS-MT

Se implementó la clase OPUSMTTranslator utilizando modelos de Helsinki-NLP disponibles en Hugging Face.

### Modelos configurados

| Dirección | Modelo |
|---|---|
| Coreano → Español | Helsinki-NLP/opus-mt-ko-es |
| Japonés → Español | Helsinki-NLP/opus-mt-ja-es |

### Pruebas realizadas

1. Carga del modelo coreano-español en GPU.
2. Traducción individual coreano-español.
3. Carga del modelo japonés-español en GPU.
4. Traducción individual japonés-español.
5. Validación de combinaciones no disponibles.
6. Traducción por lotes de tres textos.

### Resultados

Los dos modelos generaron traducciones coherentes. También se comprobó que el motor rechaza las combinaciones que no tiene configuradas y que puede procesar varios textos en una misma llamada.

### Limitaciones

OPUS-MT tiene únicamente dos direcciones configuradas en esta implementación. Para las otras diez combinaciones se utiliza NLLB-200 como motor principal.

### Pendientes

- Integración del adaptador LoRA.
- Interfaz CLI.
- Interfaz Gradio.
- Pruebas automatizadas de los motores.

## Interfaz de línea de comandos (CLI)

Se implementó la interfaz CLI en `app/cli.py` para ejecutar traducciones desde la terminal.

### Argumentos disponibles

- `--src`: idioma de origen.
- `--tgt`: idioma de destino.
- `--text`: texto que se desea traducir.
- `--engine`: motor de traducción (nllb u opus).

El motor NLLB se establece como opción predeterminada.

### Pruebas realizadas

1. Visualización de la ayuda mediante `--help`.
2. Traducción español → coreano utilizando NLLB.
3. Traducción coreano → español utilizando OPUS-MT.
4. Selección de motores mediante el argumento `--engine`.

### Resultados

La CLI ejecutó correctamente ambos motores desde Google Colab. Se comprobó que una misma interfaz permite seleccionar diferentes modelos y obtener traducciones sin modificar el código fuente.
## Interfaz gráfica con Gradio

Se desarrolló la interfaz gráfica en `app/gradio_app.py` utilizando la biblioteca Gradio.

### Funcionalidades implementadas

- Selección de idioma de origen y destino.
- Intercambio de idiomas.
- Selección del motor NLLB u OPUS-MT.
- Entrada de texto y visualización de la traducción.
- Manejo de errores cuando una combinación no está disponible.

### Pruebas realizadas

1. NLLB: español → coreano. Resultado correcto.
2. OPUS-MT: coreano → español. Resultado correcto.
3. OPUS-MT: español → coreano. Se mostró un mensaje de error controlado porque no existe un modelo configurado para ese par.

### Resultados

La interfaz se ejecutó correctamente en Google Colab mediante un enlace público de Gradio. Se comprobó la integración de ambos motores y la visualización de sus resultados.

NLLB permite realizar las 12 combinaciones entre los cuatro idiomas. OPUS-MT tiene configurados dos pares: coreano → español y japonés → español.
## Traducción de ida y vuelta (Round-trip)

Se incorporó la funcionalidad Round-trip en la interfaz Gradio para evaluar la conservación del significado durante dos traducciones consecutivas.

### Funcionamiento

1. El usuario introduce un texto en el idioma de origen.
2. Se traduce al idioma de destino.
3. El resultado se traduce nuevamente al idioma original.
4. Se muestran ambas traducciones para compararlas con el texto inicial.

Esta funcionalidad utiliza NLLB, ya que permite trabajar con las 12 combinaciones de idiomas.

### Pruebas realizadas

**Prueba 1: Español → Coreano → Español**

- Original: Hola, me gusta aprender nuevos idiomas.
- Traducción: 안녕하세요, 저는 새로운 언어를 배우는 것을 좋아합니다.
- Regreso: Hola, me gusta aprender un nuevo idioma.

**Prueba 2: Japonés → Español → Japonés**

- Original: こんにちは。私は学生です。
- Traducción: Hola. Soy una estudiante.
- Regreso: こんにちは. 私は学生です.

### Resultados

Las dos pruebas conservaron el significado general de los textos originales. Se observaron pequeñas variaciones léxicas y de puntuación, lo que demuestra que la traducción de regreso no necesariamente reproduce exactamente el texto inicial.
## Pruebas automatizadas de las 12 combinaciones

Se creó el archivo `tests/test_12_combinaciones.py` utilizando la biblioteca unittest.

### Validaciones realizadas

- Ejecución de las 12 combinaciones entre español, coreano, japonés e hindi.
- Verificación de que las traducciones no estén vacías.
- Comprobación de caracteres correspondientes al sistema de escritura del idioma destino.

### Resultados

Las pruebas se ejecutaron en Google Colab utilizando NLLB-200-600M.

- Pruebas ejecutadas: 12 combinaciones.
- Resultado: OK.
- Tiempo de ejecución: 12.779 segundos.
- No se detectaron traducciones vacías ni errores en las validaciones.

El modelo se cargó una sola vez para realizar todas las pruebas.

## Integración del adaptador LoRA

Se integró el adaptador LoRA entrenado por el Rol 3 sobre el modelo base NLLB-200 distilled 600M.

### Configuración

- Modelo base: facebook/nllb-200-distilled-600M.
- Adaptador: models/adaptador_final.
- Biblioteca: PEFT.
- Archivo de pesos: adapter_model.safetensors.

Los archivos del adaptador se mantienen localmente y no se incluyen en Git debido a su tamaño.

### Integración en Gradio

Se agregó la opción NLLB + LoRA al selector de motores de la interfaz gráfica.

La interfaz permite utilizar:
- NLLB original.
- NLLB con el adaptador LoRA.
- OPUS-MT.

### Integración en CLI

Se agregó la opción `nllb-lora` al argumento `--engine`.

Ejemplo:

`python -m app.cli --src es --tgt ko --text "Hola, ¿cómo estás?" --engine nllb-lora`

### Pruebas realizadas

1. Carga del adaptador LoRA sobre NLLB.
2. Traducción español → coreano utilizando LoRA.
3. Ejecución del motor LoRA desde la interfaz Gradio.
4. Ejecución del motor LoRA desde CLI.
5. Ejecución de NLLB original desde CLI.
6. Ejecución de OPUS-MT desde CLI.

### Resultados

El adaptador LoRA se cargó correctamente y generó traducciones. También se comprobó su integración en las interfaces gráfica y de línea de comandos.

## Pruebas finales en entorno local

Se ejecutó la prueba automatizada:

`python -m unittest tests.test_12_combinaciones -v`

### Resultados

- Prueba automatizada: test_12_combinaciones.
- Combinaciones verificadas: 12.
- Resultado: OK.
- Tiempo de ejecución: 95.483 segundos.
- No se detectaron traducciones vacías ni errores en la validación de los alfabetos de destino.

También se probaron individualmente los tres motores desde CLI:

- NLLB: correcto.
- NLLB + LoRA: correcto.
- OPUS-MT: correcto.

Las pruebas se realizaron en Windows con Python 3.11.9 y ejecución local mediante CPU.

## Estado final de Rol 2

Se completó la integración de los motores NLLB, NLLB + LoRA y OPUS-MT, así como las interfaces CLI y Gradio.

Se realizaron pruebas de traducción individual, Round-trip y pruebas automatizadas de las 12 combinaciones de idiomas.
