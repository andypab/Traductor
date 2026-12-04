"""Pruebas unitarias y de integración (con mocks) para el módulo de evaluación (Rol 4)."""

from pathlib import Path

import pandas as pd

from src.evaluation.metrics import (
    check_length,
    check_not_copy,
    check_numbers,
    check_script,
)
from src.evaluation.report import calibrate_threshold, generate_full_report
from src.evaluation.roundtrip import (
    OUTPUT_COLS,
    REQUIRED_INPUT_COLS,
    run_backtranslation_from_base,
    run_roundtrip,
)


class MockTranslator:
    """Traductor simulado que respeta exactamente la firma de la sección 4.2."""

    SAMPLES = {
        "ko": "안녕하세요 오늘 기분이 어때요",
        "ja": "こんにちは今日はどうですか",
        "hi": "नमस्ते आप आज कैसे हैं",
    }

    def translate(self, texts, src="es", tgt="ko", num_beams=4):
        if isinstance(texts, str):
            texts = [texts]
        if src == "es" and tgt in self.SAMPLES:
            return [f"{self.SAMPLES[tgt]} {i}" for i, _ in enumerate(texts)]
        return [f"{t} (vuelta)" for t in texts]


class MockLaBSEScorer:
    def similarity_pairs(self, texts_a, texts_b, batch_size=32):
        return [0.85 for _ in texts_a]


def test_frases_es_csv_contract():
    csv_path = Path("data/eval/frases_es.csv")
    assert csv_path.exists(), "Debe existir data/eval/frases_es.csv"
    df = pd.read_csv(csv_path)
    assert list(df.columns) == REQUIRED_INPUT_COLS
    assert 60 <= len(df) <= 100
    assert df["id"].is_unique
    assert df["frase_es"].notna().all()
    assert df["categoria"].nunique() >= 8


def test_automatic_checks():
    assert check_script("안녕하세요 반갑습니다", "ko") is True
    assert check_script("Hola mundo", "ko") is False

    assert check_script("こんにちは東京へ行きます", "ja") is True
    assert check_script("Hello world", "ja") is False

    assert check_script("नमस्ते भारत में आपका स्वागत है", "hi") is True
    assert check_script("Hola amigo", "hi") is False

    assert check_numbers("El vuelo cuesta 450 dólares y dura 12 horas.", "Cuesta 450 y dura 12 horas") is True
    assert check_numbers("El vuelo cuesta 450 dólares.", "El vuelo cuesta 500 dólares.") is False
    assert check_numbers("Hola sin números", "Hola de vuelta") is True

    assert check_not_copy("Hola mundo", "안녕하세요") is True
    assert check_not_copy("Hola mundo", "  hola   mundo ") is False
    assert check_not_copy("Hola mundo", "") is False

    assert check_length("Hola, ¿cómo estás hoy?", "Hola, ¿qué tal estás hoy?") is True
    assert check_length("Hola, ¿cómo estás hoy?", "") is False


def test_roundtrip_and_report_pipeline(tmp_path: Path):
    # Usar las primeras 12 frases para una prueba rápida
    df_full = pd.read_csv("data/eval/frases_es.csv").head(12)
    mini_csv = tmp_path / "frases_mini.csv"
    df_full.to_csv(mini_csv, index=False)

    out_csv = tmp_path / "roundtrip_mock.csv"
    df_out = run_roundtrip(
        phrases_csv=mini_csv,
        translator=MockTranslator(),
        output_csv=out_csv,
        pivots=("ko", "ja", "hi"),
        scorer=MockLaBSEScorer(),
    )

    assert out_csv.exists()
    assert list(df_out.columns) == OUTPUT_COLS
    assert len(df_out) == 12 * 3
    assert df_out["escritura_ok"].all()
    assert df_out["copia_ok"].all()

    reports_dir = tmp_path / "reports"
    artifacts = generate_full_report(
        csv_paths={"mock_base": out_csv},
        reports_dir=reports_dir,
        threshold=0.80,
    )
    assert artifacts["comparison_table"].exists()
    assert artifacts["plot_lang_mock_base"].exists()
    assert artifacts["plot_cat_mock_base"].exists()
    assert artifacts["calibration_sample"].exists()
    assert artifacts["human_eval_sample"].exists()


def test_calibrate_threshold(tmp_path: Path):
    labeled = pd.DataFrame(
        {
            "sim_vuelta": [0.92, 0.88, 0.82, 0.79, 0.65, 0.55],
            "conserva_manual": [1, 1, 1, 0, 0, 0],
        }
    )
    path = tmp_path / "labeled.csv"
    labeled.to_csv(path, index=False)
    th, acc, f1 = calibrate_threshold(path)
    assert 0.80 <= th <= 0.82
    assert acc == 1.0
    assert f1 == 1.0


class MockOPUSMTTranslator:
    """Simula OPUSMTTranslator del Rol 2: solo soporta ko->es y ja->es."""

    SUPPORTED = {("ko", "es"), ("ja", "es")}

    def translate(self, texts, src="ko", tgt="es", num_beams=4):
        if (src, tgt) not in self.SUPPORTED:
            raise ValueError(f"OPUS-MT no soporta {src} -> {tgt}")
        if isinstance(texts, str):
            texts = [texts]
        return [f"Traducido ({src}->es): {t}" for t in texts]


def test_backtranslation_from_base_opus_mt_mock(tmp_path: Path):
    base_df = pd.DataFrame(
        [
            {
                "id": 1,
                "categoria": "saludos",
                "es": "Hola, ¿cómo estás?",
                "pivote": "ko",
                "ida": "안녕하세요",
                "vuelta": "Hola",
                "sim_vuelta": 0.90,
                "sim_ida": 0.88,
                "chrf": 50.0,
                "escritura_ok": True,
                "numeros_ok": True,
                "copia_ok": True,
            },
            {
                "id": 1,
                "categoria": "saludos",
                "es": "Hola, ¿cómo estás?",
                "pivote": "ja",
                "ida": "こんにちは",
                "vuelta": "Hola",
                "sim_vuelta": 0.90,
                "sim_ida": 0.87,
                "chrf": 50.0,
                "escritura_ok": True,
                "numeros_ok": True,
                "copia_ok": True,
            },
            {
                "id": 1,
                "categoria": "saludos",
                "es": "Hola, ¿cómo estás?",
                "pivote": "hi",
                "ida": "नमस्ते",
                "vuelta": "Hola",
                "sim_vuelta": 0.90,
                "sim_ida": 0.89,
                "chrf": 50.0,
                "escritura_ok": True,
                "numeros_ok": True,
                "copia_ok": True,
            },
        ]
    )
    base_csv = tmp_path / "roundtrip_base.csv"
    base_df.to_csv(base_csv, index=False)

    out_csv = tmp_path / "roundtrip_opus_mt.csv"
    df_out = run_backtranslation_from_base(
        base_roundtrip_csv=base_csv,
        translator=MockOPUSMTTranslator(),
        output_csv=out_csv,
        pivots=("ko", "ja", "hi"),
        scorer=MockLaBSEScorer(),
    )

    assert out_csv.exists()
    assert list(df_out.columns) == OUTPUT_COLS
    assert list(df_out["pivote"]) == ["ko", "ja"]
    assert len(df_out) == 2
    assert df_out["escritura_ok"].all()
    assert df_out["copia_ok"].all()
