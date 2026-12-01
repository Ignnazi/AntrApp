import base64
import io
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from jinja2 import Environment, FileSystemLoader, select_autoescape
from xhtml2pdf import pisa

from ..configuracion import DIRECTORIO_PLANTILLAS, directorio_reportes
from ..dominio.catalogos import ECUACIONES, SITIOS_PLIEGUE
from . import graficos

_entorno = Environment(
    loader=FileSystemLoader(str(DIRECTORIO_PLANTILLAS)),
    autoescape=select_autoescape(["html", "xml"]),
)


def _uri_datos(png: Optional[bytes]) -> Optional[str]:
    if not png:
        return None
    return "data:image/png;base64," + base64.b64encode(png).decode("ascii")


def _fecha(valor: Any, formato: str = "%d-%m-%Y") -> str:
    if valor is None:
        return "—"
    try:
        return valor.strftime(formato)
    except AttributeError:
        return str(valor)


def _numero(valor: Any, decimales: int = 1) -> str:
    if valor is None:
        return "—"
    try:
        return f"{float(valor):.{decimales}f}"
    except (TypeError, ValueError):
        return str(valor)


def generar_pdf(ficha: dict[str, Any], guardar_copia: bool = True) -> bytes:
    evaluado = ficha["evaluado"]
    evaluacion = ficha["evaluacion"]
    resultado = ficha["resultado"]
    config = ficha["config"]

    imagen_dona = _uri_datos(
        graficos.dona_composicion(
            getattr(resultado, "kg_masa_grasa", None),
            getattr(resultado, "kg_masa_libre_grasa", None),
        )
    )
    imagen_barra = _uri_datos(graficos.barra_imc(getattr(resultado, "imc", None)))
    imagen_logo = _uri_datos(graficos.logo_png(160))

    contexto = {
        "evaluado": evaluado,
        "evaluacion": evaluacion,
        "resultado": resultado,
        "config": config,
        "pliegues": [
            {
                "nombre": SITIOS_PLIEGUE.get(p.sitio, {}).get("nombre", p.sitio.title()),
                "valor": _numero(p.valor_mm, 1),
            }
            for p in ficha["pliegues"]
        ],
        "imagen_dona": imagen_dona,
        "imagen_barra": imagen_barra,
        "imagen_logo": imagen_logo,
        "ecuacion_nombre": ECUACIONES.get(
            getattr(resultado, "formula_utilizada", "") or "", {}
        ).get("nombre", "—"),
        "recomendaciones": (resultado.recomendaciones or "").split("\n\n") if resultado else [],
        "fecha_emision": _fecha(datetime.now(), "%d-%m-%Y %H:%M"),
        "fecha_nacimiento": _fecha(getattr(evaluado, "fecha_nacimiento", None)),
        "sexo_texto": "Masculino" if getattr(evaluado, "sexo", "M") == "M" else "Femenino",
        "numero": _numero,
    }

    html = _entorno.get_template("pdf/reporte.html").render(**contexto)

    bufer = io.BytesIO()
    estado = pisa.CreatePDF(src=html, dest=bufer, encoding="utf-8")
    if estado.err:
        raise RuntimeError("No se pudo renderizar el PDF del reporte.")
    contenido = bufer.getvalue()
    bufer.close()

    if guardar_copia:
        nombre = f"{evaluacion.id:04d}_{evaluado.rut_id}.pdf".replace("/", "-").replace(" ", "_")
        (Path(directorio_reportes()) / nombre).write_bytes(contenido)

    return contenido
