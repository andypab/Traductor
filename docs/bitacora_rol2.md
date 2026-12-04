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