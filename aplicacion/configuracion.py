import os
import sys
from pathlib import Path

DIRECTORIO_PAQUETE = Path(__file__).resolve().parent
DIRECTORIO_ESTATICOS = DIRECTORIO_PAQUETE / "estaticos"
DIRECTORIO_PLANTILLAS = DIRECTORIO_PAQUETE / "plantillas"

NOMBRE_APP = "AntrApp"
VERSION_APP = "0.1.0"
SUBTITULO_APP = "Evaluación antropométrica estandarizada"

SERVIDOR = "127.0.0.1"
PUERTO_PREDETERMINADO = int(os.environ.get("ANTRAPP_PUERTO", "8765"))


def directorio_base() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return DIRECTORIO_PAQUETE.parent


def ruta_bd() -> Path:
    ruta = os.environ.get("ANTRAPP_BD")
    destino = Path(ruta) if ruta else directorio_base() / "datos" / "antrapp.db"
    destino.parent.mkdir(parents=True, exist_ok=True)
    return destino


def directorio_respaldos() -> Path:
    carpeta = directorio_base() / "respaldos"
    carpeta.mkdir(parents=True, exist_ok=True)
    return carpeta


def directorio_reportes() -> Path:
    carpeta = directorio_base() / "reportes"
    carpeta.mkdir(parents=True, exist_ok=True)
    return carpeta
