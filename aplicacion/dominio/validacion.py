from typing import Any, Mapping

from .catalogos import RANGO_EDAD, RANGOS

ETIQUETAS = {
    "peso_kg": "Peso",
    "talla_m": "Talla",
    "perimetro_cintura_cm": "Perímetro de cintura",
    "perimetro_cadera_cm": "Perímetro de cadera",
    "perimetro_brazo_cm": "Perímetro de brazo",
    "pliegue_mm": "Pliegue",
}


def _alerta(campo: str, valor: Any, mensaje: str) -> dict:
    return {"campo": campo, "valor": valor, "mensaje": mensaje}


def validar(datos: Mapping[str, Any], pliegues: Mapping[str, float]) -> list[dict]:
    alertas: list[dict] = []

    for campo, (minimo, maximo) in RANGOS.items():
        if campo == "pliegue_mm":
            continue
        valor = datos.get(campo)
        if valor is None:
            if campo == "perimetro_brazo_cm":
                continue
            alertas.append(_alerta(campo, valor, f"{ETIQUETAS[campo]} es obligatorio."))
            continue
        try:
            numero = float(valor)
        except (TypeError, ValueError):
            alertas.append(_alerta(campo, valor, f"{ETIQUETAS[campo]} debe ser numérico."))
            continue
        if numero != numero:
            alertas.append(_alerta(campo, valor, f"{ETIQUETAS[campo]} no es un número válido."))
        elif numero <= 0:
            alertas.append(_alerta(campo, valor, f"{ETIQUETAS[campo]} debe ser mayor que cero."))
        elif not (minimo <= numero <= maximo):
            alertas.append(
                _alerta(
                    campo,
                    valor,
                    f"{ETIQUETAS[campo]} fuera de rango biológico ({minimo}–{maximo}).",
                )
            )

    for sitio, valor in pliegues.items():
        minimo, maximo = RANGOS["pliegue_mm"]
        try:
            numero = float(valor)
        except (TypeError, ValueError):
            alertas.append(
                _alerta(f"pliegue.{sitio}", valor, f"El pliegue {sitio} debe ser numérico.")
            )
            continue
        if numero <= 0:
            alertas.append(
                _alerta(f"pliegue.{sitio}", valor, f"El pliegue {sitio} debe ser mayor que cero.")
            )
        elif not (minimo <= numero <= maximo):
            alertas.append(
                _alerta(
                    f"pliegue.{sitio}",
                    valor,
                    f"El pliegue {sitio} queda fuera de {minimo}–{maximo} mm.",
                )
            )

    edad = datos.get("edad")
    if edad is not None:
        try:
            if not (RANGO_EDAD[0] <= int(edad) <= RANGO_EDAD[1]):
                alertas.append(
                    _alerta(
                        "edad",
                        edad,
                        f"La edad debe estar entre {RANGO_EDAD[0]} y {RANGO_EDAD[1]} años.",
                    )
                )
        except (TypeError, ValueError):
            alertas.append(_alerta("edad", edad, "La edad debe ser numérica."))

    return alertas
