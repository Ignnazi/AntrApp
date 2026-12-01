from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlmodel import Session, select

from ..bd import obtener_sesion
from ..modelos import ConfiguracionEvaluador, Evaluado
from ..plantillas_jinja import plantillas
from ..servicios import evaluaciones

enrutador = APIRouter(tags=["vistas"])


@enrutador.get("/")
def inicio(request: Request, sesion: Session = Depends(obtener_sesion)):
    resumen = evaluaciones.resumen_panel(sesion)
    return plantillas.TemplateResponse(
        request=request,
        name="inicio.html",
        context={"activo": "inicio", **resumen},
    )


@enrutador.get("/nuevo")
def nuevo(
    request: Request,
    evaluado_id: int | None = Query(default=None),
    sesion: Session = Depends(obtener_sesion),
):
    config = sesion.get(ConfiguracionEvaluador, 1)
    evaluado = sesion.get(Evaluado, evaluado_id) if evaluado_id else None
    return plantillas.TemplateResponse(
        request=request,
        name="nuevo.html",
        context={"activo": "nuevo", "config": config, "evaluado": evaluado},
    )


@enrutador.get("/historial")
def historial(
    request: Request,
    busqueda: str = Query(default=""),
    sesion: Session = Depends(obtener_sesion),
):
    evaluados = evaluaciones.buscar_evaluados(busqueda, sesion)
    return plantillas.TemplateResponse(
        request=request,
        name="historial.html",
        context={"activo": "historial", "evaluados": evaluados, "termino": busqueda},
    )


@enrutador.get("/historial/{evaluado_id}")
def detalle(
    evaluado_id: int,
    request: Request,
    sesion: Session = Depends(obtener_sesion),
):
    evaluado = sesion.get(Evaluado, evaluado_id)
    if evaluado is None:
        raise HTTPException(status_code=404, detail="Evaluado no encontrado")
    fichas = evaluaciones.historial(evaluado_id, sesion)
    for indice, ficha in enumerate(fichas):
        previa = fichas[indice + 1] if indice + 1 < len(fichas) else None
        actual = getattr(ficha["resultado"], "pct_masa_grasa", None)
        anterior = getattr(previa["resultado"], "pct_masa_grasa", None) if previa else None
        ficha["delta"] = (
            round(actual - anterior, 2)
            if actual is not None and anterior is not None
            else None
        )
    return plantillas.TemplateResponse(
        request=request,
        name="detalle.html",
        context={"activo": "historial", "evaluado": evaluado, "fichas": fichas},
    )


@enrutador.get("/guia")
def guia(request: Request):
    return plantillas.TemplateResponse(
        request=request,
        name="guia.html",
        context={"activo": "guia"},
    )


@enrutador.get("/config")
def configuracion(request: Request, sesion: Session = Depends(obtener_sesion)):
    config = sesion.get(ConfiguracionEvaluador, 1)
    total_evaluados = len(sesion.exec(select(Evaluado)).all())
    return plantillas.TemplateResponse(
        request=request,
        name="config.html",
        context={"activo": "config", "config": config, "total_evaluados": total_evaluados},
    )
