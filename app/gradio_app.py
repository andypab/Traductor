
import gradio as gr


def translate_text(text, src, tgt, engine):
    if not text or not text.strip():
        return "Escribe un texto para traducir."

    if src == tgt:
        return "Selecciona dos idiomas diferentes."

    try:
        if engine == "NLLB":
            from src.translator.nllb import NLLBTranslator
            translator = NLLBTranslator()

        else:
            from src.translator.opus_mt import OPUSMTTranslator
            translator = OPUSMTTranslator()

        result = translator.translate(
            text,
            src=src,
            tgt=tgt
        )

        return result[0]

    except Exception as error:
        return f"Error al traducir: {error}"


def swap_languages(src, tgt):
    return tgt, src


with gr.Blocks(title="Traductor multilingüe") as demo:

    gr.Markdown("# Traductor multilingüe")
    gr.Markdown("Traduce entre español, coreano, japonés e hindi.")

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
        choices=["NLLB", "OPUS-MT"],
        value="NLLB",
        label="Motor de traducción"
    )

    text = gr.Textbox(
        lines=5,
        label="Texto original",
        placeholder="Escribe aquí el texto..."
    )

    translate_button = gr.Button("Traducir", variant="primary")

    output = gr.Textbox(
        lines=5,
        label="Traducción"
    )

    translate_button.click(
        fn=translate_text,
        inputs=[text, src, tgt, engine],
        outputs=output
    )


if __name__ == "__main__":
    demo.launch()
