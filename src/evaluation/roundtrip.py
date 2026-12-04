"""
Evaluación de traducción de ida y vuelta (es -> {ko, ja, hi} -> es) y chrF directo (Rol 4).

Contrato de salida (Sección 4.4):
resultados/roundtrip_<modelo>.csv con columnas:
id, categoria, es, pivote, ida, vuelta, sim_vuelta, sim_ida, chrf,
escritura_ok, numeros_ok, copia_ok

Funciona tanto con la clase NLLBTranslator del Rol 2 (src/translator/nllb.py)
como en modo independiente con NLLB directo si el Rol 2 aún no entrega su módulo.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Optional, Protocol, Sequence, Union

import pandas as pd

from src.evaluation.metrics import (
    LaBSEScorer,
    check_not_copy,
    check_numbers,
    check_script,
    compute_chrf,
    compute_corpus_chrf,
)

REQUIRED_INPUT_COLS = ["id", "categoria", "frase_es", "notas"]
OUTPUT_COLS = [
    "id",
    "categoria",
    "es",
    "pivote",
    "ida",
    "vuelta",
    "sim_vuelta",
    "sim_ida",
    "chrf",
    "escritura_ok",
    "numeros_ok",
    "copia_ok",
]
DEFAULT_PIVOTS = ("ko", "ja", "hi")

NLLB_LANG_CODES = {
    "es": "spa_Latn",
    "ko": "kor_Hang",
    "ja": "jpn_Jpan",
    "hi": "hin_Deva",
}


class TranslatorProtocol(Protocol):
    """Contrato de la sección 4.2 del documento rector."""

    def translate(
        self,
        texts: Union[str, Sequence[str]],
        src: str = "es",
        tgt: str = "ko",
        num_beams: int = 4,
    ) -> List[str]:
        ...


class FallbackNLLBTranslator:
    """
    Implementación directa de NLLB-200 que respeta el contrato 4.2.
    Se usa automáticamente si src/translator/nllb.py del Rol 2 aún no está disponible.
    Soporta carga opcional de adaptadores LoRA vía `adapter_path`.
    """

    def __init__(
        self,
        model_name: str = "facebook/nllb-200-distilled-600M",
        adapter_path: Optional[str] = None,
        device: Optional[str] = None,
    ) -> None:
        import torch
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

        self.model_name = model_name
        self.adapter_path = adapter_path
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")

        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        base_model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
        if adapter_path:
            from peft import PeftModel

            base_model = PeftModel.from_pretrained(base_model, adapter_path)
        self.model = base_model.to(self.device)
        self.model.eval()

    def translate(
        self,
        texts: Union[str, Sequence[str]],
        src: str = "es",
        tgt: str = "ko",
        num_beams: int = 4,
        max_new_tokens: int = 256,
    ) -> List[str]:
        import torch

        if isinstance(texts, str):
            batch = [texts]
        else:
            batch = list(texts)
        if not batch:
            return []

        src_code = NLLB_LANG_CODES[src]
        tgt_code = NLLB_LANG_CODES[tgt]
        self.tokenizer.src_lang = src_code
        forced_bos_id = self.tokenizer.convert_tokens_to_ids(tgt_code)

        inputs = self.tokenizer(
            batch,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=256,
        ).to(self.device)

        with torch.no_grad():
            generated = self.model.generate(
                **inputs,
                forced_bos_token_id=forced_bos_id,
                num_beams=num_beams,
                max_new_tokens=max_new_tokens,
            )

        return self.tokenizer.batch_decode(generated, skip_special_tokens=True)


class FallbackOPUSMTTranslator:
    """
    Implementación de respaldo de OPUS-MT compatible con src/translator/opus_mt.py
    del Rol 2. Cubre únicamente los pares disponibles en Helsinki-NLP: ko->es y ja->es.
    """

    AVAILABLE_MODELS = {
        ("ko", "es"): "Helsinki-NLP/opus-mt-ko-es",
        ("ja", "es"): "Helsinki-NLP/opus-mt-ja-es",
    }

    def __init__(self, device: Optional[str] = None) -> None:
        import torch

        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.models: Dict[tuple[str, str], tuple] = {}

    def _load_model(self, src: str, tgt: str):
        from transformers import MarianMTModel, MarianTokenizer

        pair = (src, tgt)
        if pair not in self.AVAILABLE_MODELS:
            raise ValueError(f"OPUS-MT no tiene un modelo configurado para {src} -> {tgt}.")
        if pair not in self.models:
            model_name = self.AVAILABLE_MODELS[pair]
            tokenizer = MarianTokenizer.from_pretrained(model_name)
            model = MarianMTModel.from_pretrained(model_name).to(self.device)
            model.eval()
            self.models[pair] = (tokenizer, model)
        return self.models[pair]

    def translate(
        self,
        texts: Union[str, Sequence[str]],
        src: str = "ko",
        tgt: str = "es",
        num_beams: int = 4,
        max_new_tokens: int = 256,
    ) -> List[str]:
        import torch

        if isinstance(texts, str):
            batch = [texts]
        else:
            batch = list(texts)
        if not batch:
            return []
        if any(not isinstance(t, str) or not t.strip() for t in batch):
            raise ValueError("Todos los textos deben ser cadenas no vacías.")

        tokenizer, model = self._load_model(src, tgt)
        inputs = tokenizer(
            batch,
            return_tensors="pt",
            padding=True,
            truncation=True,
        ).to(self.device)

        with torch.no_grad():
            generated = model.generate(
                **inputs,
                num_beams=num_beams,
                max_new_tokens=max_new_tokens,
            )
        return tokenizer.batch_decode(generated, skip_special_tokens=True)


def load_translator(
    backend: str = "nllb",
    model_name: str = "facebook/nllb-200-distilled-600M",
    adapter_path: Optional[str] = None,
) -> TranslatorProtocol:
    """
    Carga el traductor del Rol 2 si está disponible; si no, usa los fallbacks locales.
    """
    if backend == "nllb":
        try:
            from src.translator.nllb import NLLBTranslator  # type: ignore

            print("[Rol 4] Usando NLLBTranslator del Rol 2 (src/translator/nllb.py).")
            return NLLBTranslator(model_name=model_name, adapter_path=adapter_path)
        except ImportError:
            print(
                "[Rol 4] src/translator/nllb.py no encontrado; "
                "usando FallbackNLLBTranslator directo."
            )
            return FallbackNLLBTranslator(
                model_name=model_name,
                adapter_path=adapter_path,
            )

    if backend == "opus_mt":
        try:
            from src.translator import opus_mt as opus_mod  # type: ignore

            cls = getattr(opus_mod, "OPUSMTTranslator", None) or getattr(
                opus_mod, "OpusMTTranslator"
            )
            print(f"[Rol 4] Usando {cls.__name__} del Rol 2 (src/translator/opus_mt.py).")
            return cls()
        except (ImportError, AttributeError):
            print(
                "[Rol 4] src/translator/opus_mt.py no encontrado en esta rama; "
                "usando FallbackOPUSMTTranslator directo."
            )
            return FallbackOPUSMTTranslator()

    raise ValueError(f"Backend no soportado: {backend!r}. Usa 'nllb' o 'opus_mt'.")


def _translate_in_batches(
    translator: TranslatorProtocol,
    texts: Sequence[str],
    src: str,
    tgt: str,
    num_beams: int = 4,
    batch_size: int = 16,
) -> List[str]:
    outputs: List[str] = []
    for i in range(0, len(texts), batch_size):
        chunk = list(texts[i : i + batch_size])
        res = translator.translate(chunk, src=src, tgt=tgt, num_beams=num_beams)
        if isinstance(res, str):
            res = [res]
        outputs.extend(res)
    return outputs


def _build_roundtrip_rows(
    ids: Sequence,
    categorias: Sequence[str],
    es_texts: Sequence[str],
    pivot: str,
    mid_texts: Sequence[str],
    back_texts: Sequence[str],
    sim_vuelta_list: Sequence[float],
    sim_ida_list: Sequence[float],
) -> List[Dict]:
    rows: List[Dict] = []
    for idx in range(len(es_texts)):
        es_str = str(es_texts[idx])
        mid_str = str(mid_texts[idx])
        back_str = str(back_texts[idx])
        rows.append(
            {
                "id": ids[idx],
                "categoria": categorias[idx],
                "es": es_str,
                "pivote": pivot,
                "ida": mid_str,
                "vuelta": back_str,
                "sim_vuelta": round(float(sim_vuelta_list[idx]), 4),
                "sim_ida": round(float(sim_ida_list[idx]), 4),
                "chrf": round(compute_chrf(back_str, es_str), 2),
                "escritura_ok": check_script(mid_str, pivot),
                "numeros_ok": check_numbers(es_str, back_str),
                "copia_ok": check_not_copy(es_str, mid_str),
            }
        )
    return rows


def run_roundtrip(
    phrases_csv: Union[str, Path],
    translator: TranslatorProtocol,
    output_csv: Union[str, Path],
    pivots: Sequence[str] = DEFAULT_PIVOTS,
    num_beams: int = 4,
    batch_size: int = 16,
    scorer: Optional[LaBSEScorer] = None,
) -> pd.DataFrame:
    """
    Ejecuta la evaluación completa de ida y vuelta sobre `phrases_csv`
    y guarda el resultado en `output_csv` con el esquema de la sección 4.4.
    """
    df_in = pd.read_csv(phrases_csv)
    missing = [c for c in REQUIRED_INPUT_COLS if c not in df_in.columns]
    if missing:
        raise ValueError(f"Faltan columnas obligatorias en {phrases_csv}: {missing}")

    scorer = scorer or LaBSEScorer()
    es_texts = df_in["frase_es"].astype(str).tolist()
    ids = df_in["id"].tolist()
    categorias = df_in["categoria"].astype(str).tolist()
    rows: List[Dict] = []

    for pivot in pivots:
        print(f"[Rol 4] Evaluando pivote: es -> {pivot} -> es ({len(es_texts)} frases)...")
        try:
            mid_texts = _translate_in_batches(
                translator, es_texts, src="es", tgt=pivot, num_beams=num_beams, batch_size=batch_size
            )
            back_texts = _translate_in_batches(
                translator, mid_texts, src=pivot, tgt="es", num_beams=num_beams, batch_size=batch_size
            )
        except (KeyError, ValueError, NotImplementedError) as exc:
            print(f"[Rol 4] Aviso: par es<->{pivot} no disponible en este backend ({exc}). Se omite.")
            continue

        sim_vuelta_list = scorer.similarity_pairs(es_texts, back_texts, batch_size=batch_size)
        sim_ida_list = scorer.similarity_pairs(es_texts, mid_texts, batch_size=batch_size)
        rows.extend(
            _build_roundtrip_rows(
                ids, categorias, es_texts, pivot, mid_texts, back_texts, sim_vuelta_list, sim_ida_list
            )
        )

    df_out = pd.DataFrame(rows, columns=OUTPUT_COLS)
    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df_out.to_csv(output_path, index=False, encoding="utf-8")
    print(f"[Rol 4] Guardado: {output_path} ({len(df_out)} filas)")
    return df_out


def run_backtranslation_from_base(
    base_roundtrip_csv: Union[str, Path],
    translator: TranslatorProtocol,
    output_csv: Union[str, Path],
    pivots: Sequence[str] = DEFAULT_PIVOTS,
    num_beams: int = 4,
    batch_size: int = 16,
    scorer: Optional[LaBSEScorer] = None,
) -> pd.DataFrame:
    """
    Evalúa la traducción de vuelta (pivote -> es) reutilizando la columna `ida`
    ya generada en `base_roundtrip_csv`. Útil para backends asimétricos como
    OPUS-MT que solo disponen de modelos X -> es (ko->es, ja->es).
    """
    df_base = pd.read_csv(base_roundtrip_csv)
    required = ["id", "categoria", "es", "pivote", "ida"]
    missing = [c for c in required if c not in df_base.columns]
    if missing:
        raise ValueError(f"Faltan columnas obligatorias en {base_roundtrip_csv}: {missing}")

    scorer = scorer or LaBSEScorer()
    rows: List[Dict] = []

    for pivot in pivots:
        sub = df_base[df_base["pivote"] == pivot].reset_index(drop=True)
        if sub.empty:
            continue

        es_texts = sub["es"].astype(str).tolist()
        mid_texts = sub["ida"].astype(str).tolist()
        print(f"[Rol 4] Evaluando vuelta desde base: {pivot} -> es ({len(mid_texts)} frases)...")
        try:
            back_texts = _translate_in_batches(
                translator, mid_texts, src=pivot, tgt="es", num_beams=num_beams, batch_size=batch_size
            )
        except (KeyError, ValueError, NotImplementedError) as exc:
            print(f"[Rol 4] Aviso: par {pivot}->es no disponible en este backend ({exc}). Se omite.")
            continue

        sim_vuelta_list = scorer.similarity_pairs(es_texts, back_texts, batch_size=batch_size)
        if "sim_ida" in sub.columns and sub["sim_ida"].notna().all():
            sim_ida_list = sub["sim_ida"].astype(float).tolist()
        else:
            sim_ida_list = scorer.similarity_pairs(es_texts, mid_texts, batch_size=batch_size)

        rows.extend(
            _build_roundtrip_rows(
                sub["id"].tolist(),
                sub["categoria"].astype(str).tolist(),
                es_texts,
                pivot,
                mid_texts,
                back_texts,
                sim_vuelta_list,
                sim_ida_list,
            )
        )

    df_out = pd.DataFrame(rows, columns=OUTPUT_COLS)
    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df_out.to_csv(output_path, index=False, encoding="utf-8")
    print(f"[Rol 4] Guardado: {output_path} ({len(df_out)} filas)")
    return df_out


def evaluate_direct_test_jsonl(
    test_jsonl: Union[str, Path],
    translator: TranslatorProtocol,
    output_json: Optional[Union[str, Path]] = None,
    max_per_direction: Optional[int] = 200,
    num_beams: int = 4,
    batch_size: int = 16,
) -> Dict[str, float]:
    """
    Evaluación directa (sin ida y vuelta) midiendo chrF de corpus por dirección
    sobre `test.jsonl` entregado por el Rol 1 (Día 7).
    """
    by_dir: Dict[str, List[tuple[str, str]]] = {}
    with open(test_jsonl, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            item = json.loads(line)
            key = f"{item['src_lang']}->{item['tgt_lang']}"
            bucket = by_dir.setdefault(key, [])
            if max_per_direction is None or len(bucket) < max_per_direction:
                bucket.append((str(item["src"]), str(item["tgt"])))

    results: Dict[str, float] = {}
    for direction, pairs in sorted(by_dir.items()):
        src_lang, tgt_lang = direction.split("->")
        srcs = [p[0] for p in pairs]
        refs = [p[1] for p in pairs]
        try:
            hyps = _translate_in_batches(
                translator, srcs, src=src_lang, tgt=tgt_lang, num_beams=num_beams, batch_size=batch_size
            )
            results[direction] = round(compute_corpus_chrf(hyps, refs), 2)
        except (KeyError, ValueError, NotImplementedError) as exc:
            print(f"[Rol 4] Dirección {direction} omitida ({exc}).")

    if output_json:
        out_p = Path(output_json)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[Rol 4] chrF directo guardado en: {out_p}")

    return results


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Evaluación de ida y vuelta (Rol 4) para el traductor multilingüe."
    )
    parser.add_argument(
        "--phrases",
        default="data/eval/frases_es.csv",
        help="Ruta al CSV de frases en español (contrato 4.3).",
    )
    parser.add_argument(
        "--model-tag",
        default="base",
        help="Etiqueta del modelo para nombrar resultados/roundtrip_<tag>.csv (ej: base, opus_mt, finetuned).",
    )
    parser.add_argument(
        "--backend",
        choices=["nllb", "opus_mt"],
        default="nllb",
        help="Backend de traducción a evaluar.",
    )
    parser.add_argument(
        "--model-name",
        default="facebook/nllb-200-distilled-600M",
        help="Nombre del modelo Hugging Face (para backend nllb).",
    )
    parser.add_argument(
        "--adapter-path",
        default=None,
        help="Ruta opcional al adaptador LoRA entrenado por el Rol 3.",
    )
    parser.add_argument(
        "--pivots",
        nargs="+",
        default=list(DEFAULT_PIVOTS),
        help="Idiomas pivote a evaluar (por defecto: ko ja hi).",
    )
    parser.add_argument("--num-beams", type=int, default=4)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument(
        "--output-dir",
        default="resultados",
        help="Carpeta donde se guardará roundtrip_<model_tag>.csv.",
    )
    parser.add_argument(
        "--generate-report",
        action="store_true",
        help="Si se activa, genera también las gráficas y la tabla comparativa en reports/.",
    )
    parser.add_argument(
        "--reports-dir",
        default="reports",
        help="Carpeta de salida para gráficas y tablas si se usa --generate-report.",
    )
    parser.add_argument(
        "--test-jsonl",
        default=None,
        help="Opcional (Día 7): ruta a test.jsonl del Rol 1 para calcular chrF directo.",
    )
    parser.add_argument(
        "--from-base-csv",
        default=None,
        help="Opcional (Día 6 OPUS-MT): ruta a roundtrip_base.csv para traducir solo la vuelta (pivote -> es).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    translator = load_translator(
        backend=args.backend,
        model_name=args.model_name,
        adapter_path=args.adapter_path,
    )
    out_csv = Path(args.output_dir) / f"roundtrip_{args.model_tag}.csv"
    if args.from_base_csv:
        df = run_backtranslation_from_base(
            base_roundtrip_csv=args.from_base_csv,
            translator=translator,
            output_csv=out_csv,
            pivots=args.pivots,
            num_beams=args.num_beams,
            batch_size=args.batch_size,
        )
    else:
        df = run_roundtrip(
            phrases_csv=args.phrases,
            translator=translator,
            output_csv=out_csv,
            pivots=args.pivots,
            num_beams=args.num_beams,
            batch_size=args.batch_size,
        )

    if args.test_jsonl:
        direct_out = Path(args.output_dir) / f"direct_chrf_{args.model_tag}.json"
        evaluate_direct_test_jsonl(
            test_jsonl=args.test_jsonl,
            translator=translator,
            output_json=direct_out,
            num_beams=args.num_beams,
            batch_size=args.batch_size,
        )

    if args.generate_report:
        if df.empty:
            print("[Rol 4] Aviso: DataFrame de salida vacío; se omite la generación del reporte.")
        else:
            from src.evaluation.report import generate_full_report

            generate_full_report(
                csv_paths={args.model_tag: out_csv},
                reports_dir=args.reports_dir,
            )


if __name__ == "__main__":
    main()
