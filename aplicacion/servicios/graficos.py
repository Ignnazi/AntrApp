import io
import unicodedata
from typing import Optional

import matplotlib

matplotlib.use("Agg")

from matplotlib.figure import Figure

AZUL = "#2563eb"
AMBAR = "#f59e0b"
VERDE = "#22c55e"
ROJO = "#ef4444"
CELESTE = "#38bdf8"
TINTA = "#0f172a"
GRIS = "#64748b"


def _imagen_png(figura: Figure) -> bytes:
    bufer = io.BytesIO()
    figura.savefig(bufer, format="png", dpi=140, bbox_inches="tight", facecolor="white")
    datos = bufer.getvalue()
    bufer.close()
    return datos


def dona_composicion(kg_grasa: Optional[float], kg_magra: Optional[float]) -> Optional[bytes]:
    if kg_grasa is None or kg_magra is None or (kg_grasa + kg_magra) <= 0:
        return None

    total = kg_grasa + kg_magra
    porcentaje = kg_grasa / total * 100

    figura = Figure(figsize=(3.6, 3.6))
    eje = figura.add_subplot(111)
    eje.pie(
        [kg_grasa, kg_magra],
        colors=[AMBAR, AZUL],
        startangle=90,
        counterclock=False,
        wedgeprops={"width": 0.36, "edgecolor": "white", "linewidth": 2},
    )
    eje.text(0, 0.08, f"{porcentaje:.1f}%", ha="center", va="center",
             fontsize=20, fontweight="bold", color=TINTA)
    eje.text(0, -0.16, "masa grasa", ha="center", va="center", fontsize=9, color=GRIS)
    eje.axis("equal")
    return _imagen_png(figura)


def barra_imc(imc: Optional[float]) -> Optional[bytes]:
    if imc is None:
        return None

    figura = Figure(figsize=(6.4, 1.4))
    eje = figura.add_subplot(111)
    eje.set_xlim(12, 42)
    eje.set_ylim(0, 1)

    segmentos = (
        (12.0, 18.5, CELESTE),
        (18.5, 25.0, VERDE),
        (25.0, 30.0, AMBAR),
        (30.0, 42.0, ROJO),
    )
    for inicio, fin, color in segmentos:
        eje.barh(0.5, fin - inicio, left=inicio, height=0.34, color=color, edgecolor="white")

    posicion = min(max(imc, 12.0), 42.0)
    eje.axvline(posicion, color=TINTA, linewidth=2.5)
    eje.text(posicion, 0.92, f"{imc:.1f}", ha="center", va="bottom",
             fontsize=10, fontweight="bold", color=TINTA)

    eje.set_xticks([12, 18.5, 25, 30, 42])
    eje.set_xticklabels(["12", "18.5", "25", "30", "42"], fontsize=7, color=GRIS)
    eje.set_yticks([])
    for lado in ("top", "right", "left"):
        eje.spines[lado].set_visible(False)
    eje.spines["bottom"].set_color("#cbd5e1")
    return _imagen_png(figura)


def sin_acentos(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii")
