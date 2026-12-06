
import re
import unittest

from src.translator.nllb import NLLBTranslator


class TestDoceCombinaciones(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Cargar el modelo una sola vez para todas las pruebas.
        cls.translator = NLLBTranslator()

        cls.texts = {
            "es": "Hola, me gusta aprender idiomas.",
            "ko": "안녕하세요. 저는 언어를 배우는 것을 좋아합니다.",
            "ja": "こんにちは。私は言語を学ぶのが好きです。",
            "hi": "नमस्ते। मुझे भाषाएँ सीखना पसंद है।",
        }

        cls.scripts = {
            "es": r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]",
            "ko": r"[\uAC00-\uD7AF]",
            "ja": r"[\u3040-\u30FF\u4E00-\u9FFF]",
            "hi": r"[\u0900-\u097F]",
        }

    def test_12_combinaciones(self):

        languages = ["es", "ko", "ja", "hi"]
        total = 0

        for src in languages:
            for tgt in languages:

                if src == tgt:
                    continue

                with self.subTest(origen=src, destino=tgt):

                    result = self.translator.translate(
                        self.texts[src],
                        src=src,
                        tgt=tgt
                    )

                    self.assertTrue(
                        result and result[0].strip(),
                        f"Traducción vacía: {src} → {tgt}"
                    )

                    self.assertRegex(
                        result[0],
                        self.scripts[tgt],
                        f"El resultado no contiene el alfabeto esperado: {src} → {tgt}"
                    )

                    total += 1

        self.assertEqual(total, 12)


if __name__ == "__main__":
    unittest.main(verbosity=2)
