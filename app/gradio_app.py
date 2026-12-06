
from pathlib import Path

import gradio as gr


BASE_DIR = Path(__file__).resolve().parent.parent
ADAPTER_PATH = BASE_DIR / "models" / "adaptador_final"


def translate_text(text, src, tgt, engine, round_trip):
    if not text or not text.strip():
        return "Escribe un texto para traducir."

    if src == tgt:
        return "Selecciona dos idiomas diferentes."

    if round_trip and engine == "OPUS-MT":
        return "La traducción de ida y vuelta requiere utilizar NLLB."

    try:
        if engine in ["NLLB", "NLLB + LoRA"]:
            from src.translator.nllb import NLLBTranslator

            adapter_path = None

            if engine == "NLLB + LoRA":
                if not ADAPTER_PATH.is_dir():
                    return f"No se encontró el adaptador: {ADAPTER_PATH}"

                adapter_path = str(ADAPTER_PATH)

            translator = NLLBTranslator(
                adapter_path=adapter_path
            )

        else:
            from src.translator.opus_mt import OPUSMTTranslator
            translator = OPUSMTTranslator()

        result = translator.translate(
            text,
            src=src,
            tgt=tgt
        )[0]

        if not round_trip:
            return result

        recovered = translator.translate(
            result,
            src=tgt,
            tgt=src
        )[0]

        return (
            f"TRADUCCIÓN:\n{result}\n\n"
            f"TRADUCCIÓN DE REGRESO:\n{recovered}"
        )

    except Exception as error:
        return f"Error al traducir: {error}"


def swap_languages(src, tgt):
    return tgt, src


with gr.Blocks(title="Traductor multilingüe") as demo:

    gr.Markdown("# Traductor multilingüe")
    gr.Markdown(
        "Traduce entre español, coreano, japonés e hindi."
    )

    with gr.Row():
        src = gr.Dropdown(
            choices=["es", "ko", "ja", "hi"],
            value="es",
            label="Idioma de origen"
        )

        tgt = gr.Dropdown(
            choices=["es", "ko", "ja", "hi"],
            value="ko",
            label="Idioma de destino"
        )

    swap = gr.Button("Intercambiar idiomas")
    swap.click(
        fn=swap_languages,
        inputs=[src, tgt],
        outputs=[src, tgt]
    )

    engine = gr.Radio(
        choices=["NLLB", "NLLB + LoRA", "OPUS-MT"],
        value="NLLB",
        label="Motor de traducción"
    )

    round_trip = gr.Checkbox(
        label="Activar traducción de ida y vuelta (Round-trip)",
        value=False
    )

    text = gr.Textbox(
        lines=5,
        label="Texto original",
        placeholder="Escribe aquí el texto..."
    )

    translate_button = gr.Button(
        "Traducir",
        variant="primary"
    )

    output = gr.Textbox(
        lines=5,
        label="Traducción"
    )

    translate_button.click(
        fn=translate_text,
        inputs=[text, src, tgt, engine, round_trip],
        outputs=output
    )


if __name__ == "__main__":
    demo.launch()
