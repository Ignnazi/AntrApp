from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, Field


class PliegueEntrada(BaseModel):
    sitio: str
    valor_mm: float


class EvaluacionEntrada(BaseModel):
    evaluado_id: Optional[int] = None
    rut_id: str = ""
    nombre_completo: str = ""
    fecha_nacimiento: Optional[date] = None
    sexo: Literal["M", "F"] = "M"
    edad: Optional[int] = None
    peso_kg: Optional[float] = None
    talla_m: Optional[float] = None
    perimetro_cintura_cm: Optional[float] = None
    perimetro_cadera_cm: Optional[float] = None
    perimetro_brazo_cm: Optional[float] = None
    pliegues: list[PliegueEntrada] = Field(default_factory=list)
    ecuacion: str = "auto"
    observaciones: str = ""


class ConfiguracionEntrada(BaseModel):
    nombre_profesional: str = ""
    titulo_rol: str = ""
    ecuacion_defecto: str = "auto"
