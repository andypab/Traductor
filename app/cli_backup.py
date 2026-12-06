
import argparse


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
        choices=["nllb", "opus"],
        default="nllb",
        help="Motor de traducción. Por defecto: nllb."
    )

    args = parser.parse_args()

    try:
        if args.engine == "opus":
            from src.translator.opus_mt import OPUSMTTranslator
            translator = OPUSMTTranslator()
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
