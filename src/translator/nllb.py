
from typing import List, Union

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

from src.translator.base import Translator
from src.translator.languages import get_nllb_code


class NLLBTranslator(Translator):
    """Motor de traducción basado en NLLB-200."""

    def __init__(
        self,
        model_name: str = "facebook/nllb-200-distilled-600M",
        adapter_path: str = None,
        device: str = None,
    ):
        self.model_name = model_name
        self.adapter_path = adapter_path

        if device is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"

        self.device = device

        self.tokenizer = AutoTokenizer.from_pretrained(model_name)

        self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

        if adapter_path is not None:
            from peft import PeftModel

            self.model = PeftModel.from_pretrained(
                self.model,
                adapter_path
            )

        self.model.to(self.device)
        self.model.eval()

    def translate(
        self,
        texts: Union[str, List[str]],
        src: str = "es",
        tgt: str = "ko",
        num_beams: int = 4,
    ) -> List[str]:

        if isinstance(texts, str):
            texts = [texts]

        if not texts:
            return []

        if any(not text.strip() for text in texts):
            raise ValueError("No se permiten textos vacíos.")

        src_code = get_nllb_code(src)
        tgt_code = get_nllb_code(tgt)

        self.tokenizer.src_lang = src_code

        inputs = self.tokenizer(
            texts,
            return_tensors="pt",
            padding=True,
            truncation=True,
        ).to(self.device)

        target_id = self.tokenizer.convert_tokens_to_ids(tgt_code)

        with torch.no_grad():
            generated_tokens = self.model.generate(
                **inputs,
                forced_bos_token_id=target_id,
                num_beams=num_beams,
                max_new_tokens=256,
            )

        translations = self.tokenizer.batch_decode(
            generated_tokens,
            skip_special_tokens=True,
        )

        return translations
