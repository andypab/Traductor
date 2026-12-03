"""
Generación de reportes, gráficas, tablas comparativas, análisis de errores
y calibración de umbral (Rol 4).

Ejemplo de uso (un solo modelo o varios para la tabla comparativa):
    python -m src.evaluation.report \
        --inputs base=resultados/roundtrip_base.csv \
        --reports-dir reports

    python -m src.evaluation.report \
        --inputs base=resultados/roundtrip_base.csv \
                 opus_mt=resultados/roundtrip_opus_mt.csv \
                 finetuned=resultados/roundtrip_finetuned.csv \
        --reports-dir reports
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Dict, Mapping, Optional, Tuple, Union

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

DEFAULT_THRESHOLD = 0.80


def summarize_by_language(df: pd.DataFrame, threshold: float = DEFAULT_THRESHOLD) -> pd.DataFrame:
    """Resumen de métricas por idioma pivote (ko, ja, hi)."""
    if df.empty:
        return pd.DataFrame()
    grouped = (
        df.groupby("pivote", as_index=False)
        .agg(
            n=("id", "count"),
            sim_vuelta_mean=("sim_vuelta", "mean"),
            sim_ida_mean=("sim_ida", "mean"),
            chrf_mean=("chrf", "mean"),
            pct_conserva=("sim_vuelta", lambda s: (s >= threshold).mean() * 100.0),
            pct_escritura_ok=("escritura_ok", lambda s: s.astype(bool).mean() * 100.0),
            pct_numeros_ok=("numeros_ok", lambda s: s.astype(bool).mean() * 100.0),
            pct_copia_ok=("copia_ok", lambda s: s.astype(bool).mean() * 100.0),
        )
        .round(3)
    )
    return grouped


def summarize_by_category(df: pd.DataFrame, threshold: float = DEFAULT_THRESHOLD) -> pd.DataFrame:
    """Resumen de métricas por categoría de frase."""
    if df.empty:
        return pd.DataFrame()
    grouped = (
        df.groupby("categoria", as_index=False)
        .agg(
            n=("id", "count"),
            sim_vuelta_mean=("sim_vuelta", "mean"),
            sim_ida_mean=("sim_ida", "mean"),
            chrf_mean=("chrf", "mean"),
            pct_conserva=("sim_vuelta", lambda s: (s >= threshold).mean() * 100.0),
        )
        .sort_values("sim_vuelta_mean", ascending=True)
        .round(3)
    )
    return grouped


def plot_by_language(
    df: pd.DataFrame,
    model_name: str,
    out_path: Union[str, Path],
    threshold: float = DEFAULT_THRESHOLD,
) -> Path:
    """Gráfica de barras: similitud promedio (ida y vuelta) por idioma pivote."""
    summary = summarize_by_language(df, threshold=threshold)
    x = np.arange(len(summary))
    width = 0.35

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    bars_vuelta = ax.bar(
        x - width / 2,
        summary["sim_vuelta_mean"],
        width,
        label="Similitud vuelta (es ↔ es)",
        color="#2563EB",
    )
    bars_ida = ax.bar(
        x + width / 2,
        summary["sim_ida_mean"],
        width,
        label="Similitud ida (es ↔ pivote)",
        color="#10B981",
    )
    ax.axhline(
        threshold,
        color="#DC2626",
        linestyle="--",
        linewidth=1.2,
        label=f"Umbral ({threshold:.2f})",
    )

    ax.set_xticks(x)
    ax.set_xticklabels(summary["pivote"].str.upper())
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Similitud coseno (LaBSE)")
    ax.set_title(f"Similitud semántica promedio por idioma pivote — {model_name}")
    ax.legend(loc="lower right")
    ax.grid(axis="y", linestyle=":", alpha=0.5)

    for bars in (bars_vuelta, bars_ida):
        for bar in bars:
            h = bar.get_height()
            ax.annotate(
                f"{h:.2f}",
                xy=(bar.get_x() + bar.get_width() / 2, h),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=9,
            )

    fig.tight_layout()
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def plot_by_category(
    df: pd.DataFrame,
    model_name: str,
    out_path: Union[str, Path],
    threshold: float = DEFAULT_THRESHOLD,
) -> Path:
    """Gráfica horizontal: similitud de vuelta promedio por categoría."""
    summary = summarize_by_category(df, threshold=threshold)

    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    colors = [
        "#DC2626" if val < threshold else "#2563EB"
        for val in summary["sim_vuelta_mean"]
    ]
    bars = ax.barh(summary["categoria"], summary["sim_vuelta_mean"], color=colors)
    ax.axvline(
        threshold,
        color="#DC2626",
        linestyle="--",
        linewidth=1.2,
        label=f"Umbral ({threshold:.2f})",
    )
    ax.set_xlim(0, 1.05)
    ax.set_xlabel("Similitud coseno vuelta (LaBSE)")
    ax.set_title(f"Similitud de vuelta promedio por categoría — {model_name}")
    ax.legend(loc="lower right")
    ax.grid(axis="x", linestyle=":", alpha=0.5)

    for bar in bars:
        w = bar.get_width()
        ax.annotate(
            f"{w:.2f}",
            xy=(w, bar.get_y() + bar.get_height() / 2),
            xytext=(4, 0),
            textcoords="offset points",
            ha="left",
            va="center",
            fontsize=9,
        )

    fig.tight_layout()
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def plot_model_comparison(
    dfs_by_model: Mapping[str, pd.DataFrame],
    out_path: Union[str, Path],
    threshold: float = DEFAULT_THRESHOLD,
) -> Path:
    """Gráfica comparativa de `sim_vuelta` promedio por idioma entre modelos."""
    pivots = sorted(
        {p for df in dfs_by_model.values() for p in df["pivote"].unique().tolist()}
    )
    model_names = list(dfs_by_model.keys())
    x = np.arange(len(pivots))
    width = 0.8 / max(len(model_names), 1)
    palette = ["#2563EB", "#F59E0B", "#10B981", "#8B5CF6"]

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    for i, name in enumerate(model_names):
        df = dfs_by_model[name]
        means = [
            df.loc[df["pivote"] == p, "sim_vuelta"].mean() if p in df["pivote"].values else 0.0
            for p in pivots
        ]
        offset = (i - (len(model_names) - 1) / 2) * width
        bars = ax.bar(x + offset, means, width, label=name, color=palette[i % len(palette)])
        for bar in bars:
            h = bar.get_height()
            if h > 0:
                ax.annotate(
                    f"{h:.2f}",
                    xy=(bar.get_x() + bar.get_width() / 2, h),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha="center",
                    va="bottom",
                    fontsize=8,
                )

    ax.axhline(threshold, color="#DC2626", linestyle="--", linewidth=1.2, label=f"Umbral ({threshold:.2f})")
    ax.set_xticks(x)
    ax.set_xticklabels([p.upper() for p in pivots])
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Similitud vuelta promedio (LaBSE)")
    ax.set_title("Comparativa de modelos por idioma pivote")
    ax.legend(loc="lower right")
    ax.grid(axis="y", linestyle=":", alpha=0.5)

    fig.tight_layout()
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def generate_comparison_table(
    dfs_by_model: Mapping[str, pd.DataFrame],
    out_md_path: Union[str, Path],
    threshold: float = DEFAULT_THRESHOLD,
) -> Path:
    """Genera una tabla comparativa en Markdown lista para el informe."""
    lines = [
        "# Tabla comparativa de evaluación (ida y vuelta)",
        "",
        f"Umbral de conservación de significado: `sim_vuelta >= {threshold:.2f}`.",
        "",
        "| Modelo | Pivote | N | Sim. vuelta (LaBSE) | Sim. ida (LaBSE) | chrF | % Conserva | % Escritura OK | % Números OK | % No copia |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    for model_name, df in dfs_by_model.items():
        summary = summarize_by_language(df, threshold=threshold)
        for _, r in summary.iterrows():
            lines.append(
                f"| {model_name} | {r['pivote']} | {int(r['n'])} | "
                f"{r['sim_vuelta_mean']:.3f} | {r['sim_ida_mean']:.3f} | "
                f"{r['chrf_mean']:.2f} | {r['pct_conserva']:.1f}% | "
                f"{r['pct_escritura_ok']:.1f}% | {r['pct_numeros_ok']:.1f}% | "
                f"{r['pct_copia_ok']:.1f}% |"
            )
        # Fila global por modelo
        lines.append(
            f"| **{model_name} (global)** | **todos** | **{len(df)}** | "
            f"**{df['sim_vuelta'].mean():.3f}** | **{df['sim_ida'].mean():.3f}** | "
            f"**{df['chrf'].mean():.2f}** | **{(df['sim_vuelta'] >= threshold).mean() * 100:.1f}%** | "
            f"**{df['escritura_ok'].astype(bool).mean() * 100:.1f}%** | "
            f"**{df['numeros_ok'].astype(bool).mean() * 100:.1f}%** | "
            f"**{df['copia_ok'].astype(bool).mean() * 100:.1f}%** |"
        )

    out = Path(out_md_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def export_error_analysis(
    df: pd.DataFrame,
    out_csv_path: Union[str, Path],
    threshold: float = DEFAULT_THRESHOLD,
    top_n: int = 30,
) -> Path:
    """
    Exporta los casos problemáticos (baja similitud o fallos en chequeos automáticos)
    ordenados de menor a mayor `sim_vuelta` para el análisis de errores del Día 8.
    """
    mask_fail = (
        (df["sim_vuelta"] < threshold)
        | (~df["escritura_ok"].astype(bool))
        | (~df["numeros_ok"].astype(bool))
        | (~df["copia_ok"].astype(bool))
    )
    errors = df.loc[mask_fail].sort_values("sim_vuelta", ascending=True).head(top_n)
    out = Path(out_csv_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    errors.to_csv(out, index=False, encoding="utf-8")
    return out


def export_calibration_sample(
    df: pd.DataFrame,
    out_csv_path: Union[str, Path],
    n: int = 30,
    seed: int = 42,
) -> Path:
    """
    Día 5: genera una muestra estratificada de 30 pares para etiquetar a mano
    en la columna `conserva_manual` (1 = conserva, 0 = no conserva).
    """
    sample_n = min(n, len(df))
    sample = df.sample(n=sample_n, random_state=seed)[
        ["id", "categoria", "pivote", "es", "ida", "vuelta", "sim_vuelta"]
    ].copy()
    sample["conserva_manual"] = ""
    sample["comentario"] = ""
    out = Path(out_csv_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    sample.to_csv(out, index=False, encoding="utf-8")
    return out


def calibrate_threshold(labeled_csv: Union[str, Path]) -> Tuple[float, float, float]:
    """
    Día 5: recibe un CSV con `sim_vuelta` y `conserva_manual` (0/1) y encuentra
    el umbral entre 0.50 y 0.95 que maximiza la exactitud (accuracy) y el F1.
    Devuelve (mejor_umbral, mejor_accuracy, mejor_f1).
    """
    df = pd.read_csv(labeled_csv)
    df = df.dropna(subset=["conserva_manual"])
    y_true = df["conserva_manual"].astype(int).to_numpy()
    scores = df["sim_vuelta"].astype(float).to_numpy()

    best_th, best_acc, best_f1 = DEFAULT_THRESHOLD, 0.0, 0.0
    for th in np.arange(0.50, 0.96, 0.01):
        y_pred = (scores >= th).astype(int)
        acc = float((y_pred == y_true).mean())
        tp = int(((y_pred == 1) & (y_true == 1)).sum())
        fp = int(((y_pred == 1) & (y_true == 0)).sum())
        fn = int(((y_pred == 0) & (y_true == 1)).sum())
        f1 = (2 * tp / (2 * tp + fp + fn)) if (2 * tp + fp + fn) > 0 else 0.0
        if (f1, acc) > (best_f1, best_acc):
            best_th, best_acc, best_f1 = round(float(th), 2), round(acc, 4), round(f1, 4)

    return best_th, best_acc, best_f1


def export_human_eval_sample(
    df: pd.DataFrame,
    out_csv_path: Union[str, Path],
    n: int = 20,
    seed: int = 123,
) -> Path:
    """
    Día 5: genera la hoja de evaluación humana (20 muestras, escala 1 a 5, 2 evaluadores).
    """
    sample_n = min(n, len(df))
    sample = df.sample(n=sample_n, random_state=seed)[
        ["id", "categoria", "pivote", "es", "ida", "vuelta"]
    ].copy()
    sample["eval1_puntaje_1a5"] = ""
    sample["eval2_puntaje_1a5"] = ""
    sample["observaciones"] = ""
    out = Path(out_csv_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    sample.to_csv(out, index=False, encoding="utf-8")
    return out


def generate_full_report(
    csv_paths: Mapping[str, Union[str, Path]],
    reports_dir: Union[str, Path] = "reports",
    threshold: float = DEFAULT_THRESHOLD,
) -> Dict[str, Path]:
    """
    Genera todas las gráficas, tablas comparativas, archivos de errores y muestras
    de calibración/evaluación humana a partir de uno o varios CSV de roundtrip.
    """
    reports_path = Path(reports_dir)
    reports_path.mkdir(parents=True, exist_ok=True)

    dfs_by_model: Dict[str, pd.DataFrame] = {}
    artifacts: Dict[str, Path] = {}

    for model_name, path in csv_paths.items():
        df = pd.read_csv(path)
        dfs_by_model[model_name] = df

        artifacts[f"plot_lang_{model_name}"] = plot_by_language(
            df, model_name, reports_path / f"sim_por_idioma_{model_name}.png", threshold=threshold
        )
        artifacts[f"plot_cat_{model_name}"] = plot_by_category(
            df, model_name, reports_path / f"sim_por_categoria_{model_name}.png", threshold=threshold
        )
        artifacts[f"errors_{model_name}"] = export_error_analysis(
            df, reports_path / f"errores_{model_name}.csv", threshold=threshold
        )

    artifacts["comparison_table"] = generate_comparison_table(
        dfs_by_model, reports_path / "tabla_comparativa.md", threshold=threshold
    )

    if len(dfs_by_model) >= 2:
        artifacts["plot_comparison"] = plot_model_comparison(
            dfs_by_model, reports_path / "comparativa_modelos.png", threshold=threshold
        )

    # Generar plantillas del Día 5 usando el primer modelo (normalmente base)
    first_df = next(iter(dfs_by_model.values()))
    artifacts["calibration_sample"] = export_calibration_sample(
        first_df, reports_path / "muestra_calibracion_30.csv"
    )
    artifacts["human_eval_sample"] = export_human_eval_sample(
        first_df, reports_path / "muestra_humana_20.csv"
    )

    print(f"[Rol 4] Reporte generado en {reports_path}/ ({len(artifacts)} archivos).")
    return artifacts


def _parse_inputs(items: list[str]) -> Dict[str, Path]:
    parsed: Dict[str, Path] = {}
    for item in items:
        if "=" in item:
            name, path = item.split("=", 1)
            parsed[name.strip()] = Path(path.strip())
        else:
            p = Path(item)
            name = p.stem.replace("roundtrip_", "")
            parsed[name] = p
    return parsed


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Genera gráficas, tabla comparativa y análisis de errores (Rol 4)."
    )
    parser.add_argument(
        "--inputs",
        nargs="+",
        required=False,
        help="Lista de CSVs en formato nombre=ruta.csv (ej: base=resultados/roundtrip_base.csv).",
    )
    parser.add_argument("--reports-dir", default="reports")
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD)
    parser.add_argument(
        "--calibrate",
        default=None,
        help="Opcional (Día 5): ruta al CSV etiquetado a mano para calcular el umbral óptimo.",
    )
    args = parser.parse_args()

    if args.calibrate:
        th, acc, f1 = calibrate_threshold(args.calibrate)
        print(f"[Rol 4] Umbral óptimo: {th:.2f} (accuracy={acc:.4f}, F1={f1:.4f})")

    if args.inputs:
        csv_paths = _parse_inputs(args.inputs)
        generate_full_report(
            csv_paths=csv_paths,
            reports_dir=args.reports_dir,
            threshold=args.threshold,
        )


if __name__ == "__main__":
    main()
