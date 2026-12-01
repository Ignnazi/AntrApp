from dataclasses import dataclass, field
from datetime import date
from math import log10
from typing import Mapping, Optional

from .catalogos import (
    DW_SITIOS,
    ECUACIONES,
    FAULKNER_SITIOS,
    GRASA_REFERENCIA,
    ICC_UMBRAL,
    IMC_CORTES,
    RANGO_EDAD,
)

DW_COEFICIENTES: dict[str, tuple[tuple[int, int, float, float], ...]] = {
    "M": (
        (17, 19, 1.1620, 0.0630),
        (20, 29, 1.1631, 0.0632),
        (30, 39, 1.1422, 0.0544),
        (40, 49, 1.1620, 0.0700),
        (50, 200, 1.1715, 0.0779),
    ),
    "F": (
        (17, 19, 1.1549, 0.0678),
        (20, 29, 1.1599, 0.0717),
        (30, 39, 1.1423, 0.0632),
        (40, 49, 1.1333, 0.0612),
        (50, 200, 1.1339, 0.0645),
    ),
}


@dataclass
class ResultadoCalculo:
    formula_utilizada: str
    imc: float
    icc: float
    pct_masa_grasa: Optional[float]
    kg_masa_grasa: Optional[float]
    kg_masa_libre_grasa: Optional[float]
    clasificacion_imc: str
    clasificacion_icc: str
    clasificacion_grasa: str
    advertencias: list[str] = field(default_factory=list)


def edad_en_anios(nacimiento: Optional[date], referencia: Optional[date] = None) -> Optional[int]:
    if nacimiento is None:
        return None
    hoy = referencia or date.today()
    return hoy.year - nacimiento.year - ((hoy.month, hoy.day) < (nacimiento.month, nacimiento.day))


def calcular_imc(peso_kg: float, talla_m: float) -> float:
    return peso_kg / (talla_m ** 2)


def calcular_icc(cintura_cm: float, cadera_cm: float) -> float:
    return cintura_cm / cadera_cm


def siri(densidad: float) -> float:
    return (495.0 / densidad) - 450.0


def faulkner(pliegues: Mapping[str, float]) -> float:
    total = sum(pliegues[sitio] for sitio in FAULKNER_SITIOS)
    return total * 0.153 + 5.783


def _coeficientes_dw(edad: int, sexo: str) -> tuple[float, float, tuple[int, int]]:
    tabla = DW_COEFICIENTES.get(sexo.upper(), DW_COEFICIENTES["M"])
    for minimo, maximo, c, m in tabla:
        if minimo <= edad <= maximo:
            return c, m, (minimo, maximo)
    extremo = tabla[0] if edad < 17 else tabla[-1]
    return extremo[2], extremo[3], (extremo[0], extremo[1])


def durnin_womersley(pliegues: Mapping[str, float], edad: int, sexo: str) -> float:
    total = sum(pliegues[sitio] for sitio in DW_SITIOS)
    if total <= 0:
        raise ValueError("La suma de pliegues debe ser mayor que cero.")
    c, m, _ = _coeficientes_dw(edad, sexo)
    densidad = c - m * log10(total)
    return siri(densidad)


def _requiere(ecuacion: str, pliegues: Mapping[str, float]) -> list[str]:
    return [sitio for sitio in ECUACIONES[ecuacion]["sitios"] if sitio not in pliegues]


def elegir_ecuacion(
    ecuacion: str, pliegues: Mapping[str, float], edad: Optional[int]
) -> tuple[str, list[str]]:
    advertencias: list[str] = []
    if ecuacion not in ECUACIONES:
        advertencias.append(f"Ecuación '{ecuacion}' desconocida; se usa la automática.")
        ecuacion = "auto"

    if ecuacion == "auto":
        if not _requiere("durnin_womersley", pliegues) and edad is not None:
            return "durnin_womersley", advertencias
        if not _requiere("faulkner", pliegues):
            return "faulkner", advertencias
        faltantes = _requiere("faulkner", pliegues)
        return "ninguna", [f"Faltan pliegues para calcular: {', '.join(faltantes)}."]

    faltantes = _requiere(ecuacion, pliegues)
    if faltantes:
        return "ninguna", [
            f"Faltan pliegues para {ECUACIONES[ecuacion]['nombre']}: {', '.join(faltantes)}."
        ]
    if ecuacion == "durnin_womersley" and edad is None:
        return "ninguna", ["Durnin-Womersley requiere la fecha de nacimiento para obtener la edad."]
    return ecuacion, advertencias


def clasificar_imc(imc: float) -> str:
    for corte, etiqueta in IMC_CORTES:
        if imc < corte:
            return etiqueta
    return IMC_CORTES[-1][1]


def clasificar_icc(icc: float, sexo: str) -> str:
    umbral = ICC_UMBRAL.get(sexo.upper(), ICC_UMBRAL["M"])
    return "Riesgo elevado" if icc > umbral else "Rango esperado"


def clasificar_grasa(pct: float, sexo: str) -> str:
    tabla = GRASA_REFERENCIA.get(sexo.upper(), GRASA_REFERENCIA["M"])
    for corte, etiqueta in tabla:
        if pct < corte:
            return etiqueta
    return tabla[-1][1]


def calcular(
    *,
    peso_kg: float,
    talla_m: float,
    cintura_cm: float,
    cadera_cm: float,
    pliegues: Mapping[str, float],
    edad: Optional[int],
    sexo: str,
    ecuacion: str = "auto",
) -> ResultadoCalculo:
    advertencias: list[str] = []
    imc = calcular_imc(peso_kg, talla_m)
    icc = calcular_icc(cintura_cm, cadera_cm)

    if edad is not None and not (RANGO_EDAD[0] <= edad <= RANGO_EDAD[1]):
        advertencias.append(f"La edad ({edad}) queda fuera del rango de referencia {RANGO_EDAD}.")

    efectiva, avisos = elegir_ecuacion(ecuacion, pliegues, edad)
    advertencias.extend(avisos)

    pct: Optional[float] = None
    kg_grasa: Optional[float] = None
    kg_magra: Optional[float] = None

    if efectiva == "faulkner":
        pct = faulkner(pliegues)
    elif efectiva == "durnin_womersley":
        pct = durnin_womersley(pliegues, int(edad), sexo)

    if pct is not None:
        pct = round(min(max(pct, 2.0), 60.0), 2)
        kg_grasa = round(peso_kg * pct / 100.0, 2)
        kg_magra = round(peso_kg - kg_grasa, 2)

    return ResultadoCalculo(
        formula_utilizada=efectiva,
        imc=round(imc, 2),
        icc=round(icc, 3),
        pct_masa_grasa=pct,
        kg_masa_grasa=kg_grasa,
        kg_masa_libre_grasa=kg_magra,
        clasificacion_imc=clasificar_imc(imc),
        clasificacion_icc=clasificar_icc(icc, sexo),
        clasificacion_grasa=clasificar_grasa(pct, sexo) if pct is not None else "Sin datos",
        advertencias=advertencias,
    )
