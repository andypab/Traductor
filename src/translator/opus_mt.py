
from typing import List, Union

import torch
from transformers import MarianMTModel, MarianTokenizer

from src.translator.base import Translator


class OPUSMTTranslator(Translator):
    """Motor de traducción basado en modelos OPUS-MT."""

    AVAILABLE_MODELS = {
        ("ko", "es"): "Helsinki-NLP/opus-mt-ko-es",
        ("ja", "es"): "Helsinki-NLP/opus-mt-ja-es",
    }

    def __init__(self, device: str = None):
        if device is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"

        self.device = device
        self.models = {}

    def _load_model(self, src: str, tgt: str):
        pair = (src, tgt)

        if pair not in self.AVAILABLE_MODELS:
            raise ValueError(
                f"OPUS-MT no tiene un modelo configurado para "
                f"{src} → {tgt}."
            )

        if pair not in self.models:
            model_name = self.AVAILABLE_MODELS[pair]

            tokenizer = MarianTokenizer.from_pretrained(model_name)
            model = MarianMTModel.from_pretrained(model_name)

            model.to(self.device)
            model.eval()

            self.models[pair] = (tokenizer, model)

        return self.models[pair]

    def translate(
        self,
        texts: Union[str, List[str]],
        src: str = "ko",
        tgt: str = "es",
        num_beams: int = 4,
    ) -> List[str]:

        if isinstance(texts, str):
            texts = [texts]

        if not texts:
            return []

        if any(not isinstance(text, str) or not text.strip() for text in texts):
            raise ValueError("Todos los textos deben ser cadenas no vacías.")

        tokenizer, model = self._load_model(src, tgt)

        inputs = tokenizer(
            texts,
            return_tensors="pt",
            padding=True,
            truncation=True,
        ).to(self.device)

        with torch.no_grad():
            generated_tokens = model.generate(
                **inputs,
                num_beams=num_beams,
                max_new_tokens=256,
            )

        return tokenizer.batch_decode(
            generated_tokens,
            skip_special_tokens=True,
        )
