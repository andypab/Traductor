# Traductor multilingüe

Proyecto académico de traducción automática entre español, coreano, japonés e hindi, desarrollado en Python mediante modelos de traducción preentrenados.

## 1. Idiomas disponibles

| Código | Idioma |
|---|---|
| es | Español |
| ko | Coreano |
| ja | Japonés |
| hi | Hindi |

El motor principal utiliza el modelo `facebook/nllb-200-distilled-600M`, que permite realizar traducciones en las 12 combinaciones posibles entre los cuatro idiomas.

## 2. Tecnologías utilizadas

- Python
- PyTorch
- Hugging Face Transformers
- NLLB-200
- OPUS-MT
- Gradio

## 3. Instalación

Clonar el repositorio:

```bash
git clone https://github.com/andypab/Traductor.git
cd Traductor
```

Instalar las dependencias:

```bash
pip install -r requirements.txt
```

**Nota:** Se recomienda utilizar Google Colab con GPU para ejecutar NLLB-200, debido a los recursos que requiere el modelo.

## 4. Uso del motor de traducción

### NLLB

```python
from src.translator.nllb import NLLBTranslator

translator = NLLBTranslator()

resultado = translator.translate(
    "Hola, ¿cómo estás?",
    src="es",
    tgt="ko"
)

print(resultado[0])
```

### Traducción por lotes

```python
textos = [
    "Hola, ¿cómo estás?",
    "Me gusta aprender idiomas."
]

resultados = translator.translate(
    textos,
    src="es",
    tgt="ja"
)

print(resultados)
```

## 5. Interfaz de línea de comandos (CLI)

Ejemplo de español a coreano:

```bash
python -m app.cli --src es --tgt ko --text "Hola, ¿cómo estás?" --engine nllb
```

Ejemplo de coreano a español mediante OPUS-MT:

```bash
python -m app.cli --src ko --tgt es --text "안녕하세요" --engine opus
```

## 6. Interfaz gráfica

Para iniciar la interfaz de Gradio:

```bash
python -m app.gradio_app
```

La interfaz permite seleccionar los idiomas de origen y destino, elegir el motor de traducción y realizar traducciones de ida y vuelta (Round-trip).

En Google Colab se puede generar un enlace público mediante la opción `share=True`.

## 7. Backend OPUS-MT

El proyecto incluye un backend alternativo basado en modelos OPUS-MT.

Actualmente tiene configuradas las siguientes combinaciones:

- Coreano → Español.
- Japonés → Español.

Las combinaciones no configuradas generan un mensaje de error controlado.

## 8. Pruebas

Para ejecutar las pruebas automatizadas:

```bash
PYTHONPATH=. python tests/test_12_combinaciones.py
```

Se comprueba que las 12 combinaciones de NLLB produzcan resultados no vacíos y que el texto generado contenga caracteres del sistema de escritura esperado.

## 9. Licencia del modelo

El modelo NLLB-200-distilled-600M está publicado bajo la licencia CC-BY-NC-4.0. Su uso debe respetar las condiciones de atribución y uso no comercial.

**Modelo:** [facebook/nllb-200-distilled-600M](https://huggingface.co/facebook/nllb-200-distilled-600M)