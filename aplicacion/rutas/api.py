from datetime import datetime
from io import BytesIO

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse, StreamingResponse
from sqlmodel import Session

from ..bd import obtener_sesion
from ..configuracion import ruta_bd
from ..esquemas import ConfiguracionEntrada, EvaluacionEntrada
from ..modelos import ConfiguracionEvaluador
from ..servicios import evaluaciones, reportes

enrutador = APIRouter(prefix="/api", tags=["api"])


@enrutador.post("/calcular")
def calcular(payload: EvaluacionEntrada):
    return evaluaciones.preparar(payload)


@enrutador.post("/evaluaciones")
def crear_evaluacion(payload: EvaluacionEntrada, sesion: Session = Depends(obtener_sesion)):
    try:
        return evaluaciones.guardar(payload, sesion)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@enrutador.get("/evaluaciones/{evaluacion_id}/pdf")
def descargar_pdf(evaluacion_id: int, sesion: Session = Depends(obtener_sesion)):
    ficha = evaluaciones.obtener_ficha(evaluacion_id, sesion)
    if ficha is None:
        raise HTTPException(status_code=404, detail="Evaluación no encontrada")
    try:
        contenido = reportes.generar_pdf(ficha)
    except RuntimeError as error:
        raise HTTPException(status_code=500, detail=str(error)) from error

    nombre = f"antrapp_reporte_{evaluacion_id:04d}.pdf"
    return StreamingResponse(
        BytesIO(contenido),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{nombre}"'},
    )


@enrutador.get("/buscar")
def buscar(busqueda: str = Query(default=""), sesion: Session = Depends(obtener_sesion)):
    return [
        {"id": e.id, "rut_id": e.rut_id, "nombre_completo": e.nombre_completo}
        for e in evaluaciones.buscar_evaluados(busqueda, sesion)
    ]


@enrutador.get("/config")
def leer_config(sesion: Session = Depends(obtener_sesion)):
    return sesion.get(ConfiguracionEvaluador, 1)


@enrutador.post("/config")
def guardar_config(payload: ConfiguracionEntrada, sesion: Session = Depends(obtener_sesion)):
    config = sesion.get(ConfiguracionEvaluador, 1) or ConfiguracionEvaluador(id=1)
    config.nombre_profesional = payload.nombre_profesional
    config.titulo_rol = payload.titulo_rol
    config.ecuacion_defecto = payload.ecuacion_defecto
    config.fecha_actualizacion = datetime.now()
    sesion.add(config)
    sesion.commit()
    sesion.refresh(config)
    return {"ok": True, "config": config}


@enrutador.get("/respaldo")
def respaldar(sesion: Session = Depends(obtener_sesion)):
    origen = ruta_bd()
    if not origen.exists():
        raise HTTPException(status_code=404, detail="La base de datos aún no existe")
    sesion.commit()
    nombre = f"antrapp_respaldo_{datetime.now():%Y%m%d_%H%M}.db"
    return FileResponse(origen, media_type="application/octet-stream", filename=nombre)
