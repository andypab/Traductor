
import argparse
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
ADAPTER_PATH = BASE_DIR / "models" / "adaptador_final"


def main():
    parser = argparse.ArgumentParser(
        description="Traductor multilingüe español, coreano, japonés e hindi."
    )

    parser.add_argument(
        "--src",
        required=True,
        choices=["es", "ko", "ja", "hi"],
        help="Idioma de origen."
    )

    parser.add_argument(
        "--tgt",
        required=True,
        choices=["es", "ko", "ja", "hi"],
        help="Idioma de destino."
    )

    parser.add_argument(
        "--text",
        required=True,
        help="Texto que se desea traducir."
    )

    parser.add_argument(
        "--engine",
        choices=["nllb", "nllb-lora", "opus"],
        default="nllb",
        help="Motor: nllb, nllb-lora u opus."
    )

    args = parser.parse_args()

    try:
        if args.engine == "opus":
            from src.translator.opus_mt import OPUSMTTranslator
            translator = OPUSMTTranslator()

        elif args.engine == "nllb-lora":
            from src.translator.nllb import NLLBTranslator

            if not ADAPTER_PATH.is_dir():
                raise FileNotFoundError(
                    f"No se encontró el adaptador LoRA: {ADAPTER_PATH}"
                )

            translator = NLLBTranslator(
                adapter_path=str(ADAPTER_PATH)
            )

        else:
            from src.translator.nllb import NLLBTranslator
            translator = NLLBTranslator()

        result = translator.translate(
            args.text,
            src=args.src,
            tgt=args.tgt
        )

        print("\nTraducción:")
        print(result[0])

    except (ValueError, OSError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
