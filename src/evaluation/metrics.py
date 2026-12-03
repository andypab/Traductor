"""
Métricas y chequeos automáticos para la evaluación de traducción (Rol 4).

Incluye:
- Similitud semántica coseno con LaBSE (sentence-transformers/LaBSE).
- chrF a nivel de frase y de corpus con sacrebleu (preferido sobre BLEU porque
  japonés y coreano no separan palabras con espacios).
- Chequeos automáticos: escritura Unicode correcta, conservación de números,
  detección de copia literal y proporción de longitud razonable.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Iterable, List, Optional, Sequence

import numpy as np

# Rangos Unicode oficiales por idioma (Sección 6 y 9 del documento rector)
SCRIPT_RANGES = {
    "ko": [
        (0xAC00, 0xD7A3),  # Hangul Syllables
        (0x1100, 0x11FF),  # Hangul Jamo
        (0x3130, 0x318F),  # Hangul Compatibility Jamo
    ],
    "ja": [
        (0x3040, 0x30FF),  # Hiragana + Katakana
        (0x4E00, 0x9FFF),  # CJK Unified Ideographs (Kanji)
        (0x3400, 0x4DBF),  # CJK Extension A
    ],
    "hi": [
        (0x0900, 0x097F),  # Devanagari
    ],
    "es": [
        (0x0041, 0x005A),  # A-Z
        (0x0061, 0x007A),  # a-z
        (0x00C0, 0x00FF),  # Latin-1 Supplement (acentos, ñ)
    ],
}

# Mapa para normalizar dígitos Devanagari y fullwidth a ASCII
_DIGIT_TRANSLATION = str.maketrans(
    "०१२३४५६७८९０１２３４５６７８９",
    "01234567890123456789",
)

_NUMBER_RE = re.compile(r"-?\d+(?:[.,]\d+)?")


def _char_in_ranges(ch: str, ranges: Sequence[tuple[int, int]]) -> bool:
    code = ord(ch)
    return any(low <= code <= high for low, high in ranges)


def check_script(text: str, lang: str, min_ratio: float = 0.5) -> bool:
    """
    Verifica que el texto esté escrito mayoritariamente en el sistema de escritura
    correspondiente al idioma `lang` ('es', 'ko', 'ja', 'hi').

    Ignora espacios, dígitos y signos de puntuación.
    """
    if not text or not text.strip():
        return False
    if lang not in SCRIPT_RANGES:
        raise ValueError(f"Idioma no soportado para chequeo de escritura: {lang!r}")

    ranges = SCRIPT_RANGES[lang]
    letter_chars = [ch for ch in text if unicodedata.category(ch).startswith("L")]
    if not letter_chars:
        return False

    matching = sum(1 for ch in letter_chars if _char_in_ranges(ch, ranges))
    return (matching / len(letter_chars)) >= min_ratio


def extract_numbers(text: str) -> List[str]:
    """Extrae números (enteros, negativos o decimales) normalizando dígitos."""
    if not text:
        return []
    normalized = text.translate(_DIGIT_TRANSLATION)
    return _NUMBER_RE.findall(normalized)


def check_numbers(src_text: str, tgt_text: str) -> bool:
    """
    Verifica que todos los números presentes en `src_text` aparezcan en `tgt_text`.
    Si `src_text` no contiene números, devuelve True.
    """
    src_nums = extract_numbers(src_text)
    if not src_nums:
        return True
    tgt_nums = extract_numbers(tgt_text)
    # Normalizar coma/punto decimal para tolerar formato local (10.5 vs 10,5)
    tgt_norm = [n.replace(",", ".") for n in tgt_nums]
    for num in src_nums:
        num_norm = num.replace(",", ".")
        if num_norm not in tgt_norm:
            return False
    return True


def _normalize_for_copy(text: str) -> str:
    cleaned = re.sub(r"\s+", " ", (text or "").strip().lower())
    return cleaned


def check_not_copy(src_text: str, mid_text: str) -> bool:
    """
    Devuelve True si `mid_text` NO está vacío y NO es una copia literal de `src_text`.
    (Un traductor que simplemente copia el texto en español fallaría este chequeo).
    """
    mid_norm = _normalize_for_copy(mid_text)
    if not mid_norm:
        return False
    src_norm = _normalize_for_copy(src_text)
    return mid_norm != src_norm


def check_length(
    src_text: str,
    back_text: str,
    min_ratio: float = 0.35,
    max_ratio: float = 2.8,
) -> bool:
    """
    Verifica que la longitud de la traducción de vuelta sea razonable respecto
    al texto original en español (detecta truncamientos o bucles repetitivos).
    """
    src_len = len((src_text or "").strip())
    back_len = len((back_text or "").strip())
    if src_len == 0 or back_len == 0:
        return False
    ratio = back_len / src_len
    return min_ratio <= ratio <= max_ratio


def compute_chrf(hypothesis: str, reference: str) -> float:
    """
    Calcula chrF a nivel de oración (0 a 100) usando sacrebleu.
    """
    import sacrebleu

    hyp = (hypothesis or "").strip()
    ref = (reference or "").strip()
    if not hyp or not ref:
        return 0.0
    return float(sacrebleu.sentence_chrf(hyp, [ref]).score)


def compute_corpus_chrf(hypotheses: Sequence[str], references: Sequence[str]) -> float:
    """
    Calcula chrF a nivel de corpus (0 a 100) usando sacrebleu.
    Útil para la evaluación directa sobre test.jsonl (Día 7).
    """
    import sacrebleu

    if len(hypotheses) != len(references):
        raise ValueError("hypotheses y references deben tener la misma longitud.")
    if not hypotheses:
        return 0.0
    return float(sacrebleu.corpus_chrf(list(hypotheses), [list(references)]).score)


class LaBSEScorer:
    """
    Calcula similitud semántica coseno entre pares de frases usando LaBSE.
    LaBSE es multilingüe: funciona tanto para (es, vuelta_es) como para (es, ida_ko/ja/hi).
    """

    def __init__(
        self,
        model_name: str = "sentence-transformers/LaBSE",
        device: Optional[str] = None,
    ) -> None:
        self.model_name = model_name
        self.device = device
        self._model = None

    def _load(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name, device=self.device)
        return self._model

    def similarity_pairs(
        self,
        texts_a: Sequence[str],
        texts_b: Sequence[str],
        batch_size: int = 32,
    ) -> List[float]:
        """Devuelve la similitud coseno para cada par (texts_a[i], texts_b[i])."""
        if len(texts_a) != len(texts_b):
            raise ValueError("texts_a y texts_b deben tener la misma longitud.")
        if not texts_a:
            return []

        model = self._load()
        emb_a = model.encode(
            list(texts_a),
            batch_size=batch_size,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        emb_b = model.encode(
            list(texts_b),
            batch_size=batch_size,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        scores = np.sum(np.asarray(emb_a) * np.asarray(emb_b), axis=1)
        return [float(s) for s in scores]

    def similarity(self, text_a: str, text_b: str) -> float:
        """Devuelve la similitud coseno para un único par de frases."""
        return self.similarity_pairs([text_a], [text_b])[0]


def evaluate_checks(
    es_text: str,
    mid_text: str,
    back_text: str,
    pivot_lang: str,
) -> dict:
    """Ejecuta todos los chequeos automáticos sobre una tripleta (es, ida, vuelta)."""
    return {
        "escritura_ok": check_script(mid_text, pivot_lang),
        "numeros_ok": check_numbers(es_text, back_text),
        "copia_ok": check_not_copy(es_text, mid_text),
        "longitud_ok": check_length(es_text, back_text),
    }
