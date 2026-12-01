from datetime import datetime
from typing import Any, Optional

from sqlmodel import Session, select

from ..dominio import recomendaciones
from ..dominio.ecuaciones import ResultadoCalculo, calcular, edad_en_anios
from ..dominio.validacion import validar
from ..esquemas import EvaluacionEntrada
from ..modelos import ConfiguracionEvaluador, Evaluacion, Evaluado, Pliegue, Resultado


def _datos_base(payload: EvaluacionEntrada) -> dict[str, Any]:
    return {
        "peso_kg": payload.peso_kg,
        "talla_m": payload.talla_m,
        "perimetro_cintura_cm": payload.perimetro_cintura_cm,
        "perimetro_cadera_cm": payload.perimetro_cadera_cm,
        "perimetro_brazo_cm": payload.perimetro_brazo_cm,
    }


def _pliegues_dict(payload: EvaluacionEntrada) -> dict[str, float]:
    return {p.sitio: float(p.valor_mm) for p in payload.pliegues if p.sitio}


def _edad(payload: EvaluacionEntrada) -> Optional[int]:
    if payload.edad is not None:
        return int(payload.edad)
    return edad_en_anios(payload.fecha_nacimiento)


def serializar(resultado: ResultadoCalculo) -> dict[str, Any]:
    return {
        "formula_utilizada": resultado.formula_utilizada,
        "imc": resultado.imc,
        "icc": resultado.icc,
        "pct_masa_grasa": resultado.pct_masa_grasa,
        "kg_masa_grasa": resultado.kg_masa_grasa,
        "kg_masa_libre_grasa": resultado.kg_masa_libre_grasa,
        "clasificacion_imc": resultado.clasificacion_imc,
        "clasificacion_icc": resultado.clasificacion_icc,
        "clasificacion_grasa": resultado.clasificacion_grasa,
        "advertencias": resultado.advertencias,
    }


def preparar(payload: EvaluacionEntrada) -> dict[str, Any]:
    datos = _datos_base(payload)
    pliegues = _pliegues_dict(payload)
    edad = _edad(payload)
    datos["edad"] = edad

    alertas = validar(datos, pliegues)
    if alertas:
        return {"valido": False, "alertas": alertas, "resultado": None, "recomendaciones": []}

    resultado = calcular(
        peso_kg=float(payload.peso_kg or 0),
        talla_m=float(payload.talla_m or 0),
        cintura_cm=float(payload.perimetro_cintura_cm or 0),
        cadera_cm=float(payload.perimetro_cadera_cm or 0),
        pliegues=pliegues,
        edad=edad,
        sexo=payload.sexo,
        ecuacion=payload.ecuacion,
    )

    bloques = recomendaciones.generar(resultado)
    return {
        "valido": True,
        "alertas": [],
        "resultado": serializar(resultado),
        "recomendaciones": bloques,
        "edad": edad,
    }


def _resolver_evaluado(payload: EvaluacionEntrada, sesion: Session) -> Evaluado:
    if payload.evaluado_id:
        existente = sesion.get(Evaluado, payload.evaluado_id)
        if existente is not None:
            return existente

    rut = (payload.rut_id or "").strip()
    nombre = (payload.nombre_completo or "").strip()
    if not rut:
        raise ValueError("El RUT o identificador del evaluado es obligatorio.")
    if not nombre:
        raise ValueError("El nombre del evaluado es obligatorio.")

    encontrado = sesion.exec(select(Evaluado).where(Evaluado.rut_id == rut)).first()
    if encontrado is not None:
        encontrado.nombre_completo = nombre
        if payload.fecha_nacimiento is not None:
            encontrado.fecha_nacimiento = payload.fecha_nacimiento
        encontrado.sexo = payload.sexo
        sesion.add(encontrado)
        return encontrado

    nuevo = Evaluado(
        rut_id=rut,
        nombre_completo=nombre,
        fecha_nacimiento=payload.fecha_nacimiento,
        sexo=payload.sexo,
    )
    sesion.add(nuevo)
    sesion.flush()
    return nuevo


def guardar(payload: EvaluacionEntrada, sesion: Session) -> dict[str, Any]:
    preparado = preparar(payload)
    if not preparado["valido"]:
        return preparado

    evaluado = _resolver_evaluado(payload, sesion)

    evaluacion = Evaluacion(
        evaluado_id=evaluado.id,
        peso_kg=float(payload.peso_kg or 0),
        talla_m=float(payload.talla_m or 0),
        perimetro_cintura_cm=float(payload.perimetro_cintura_cm or 0),
        perimetro_cadera_cm=float(payload.perimetro_cadera_cm or 0),
        perimetro_brazo_cm=payload.perimetro_brazo_cm,
        observaciones=payload.observaciones or "",
    )
    sesion.add(evaluacion)
    sesion.flush()

    for sitio, valor in _pliegues_dict(payload).items():
        sesion.add(Pliegue(evaluacion_id=evaluacion.id, sitio=sitio, valor_mm=valor))

    datos = preparado["resultado"]
    resultado = Resultado(
        evaluacion_id=evaluacion.id,
        formula_utilizada=datos["formula_utilizada"],
        imc=datos["imc"],
        icc=datos["icc"],
        pct_masa_grasa=datos["pct_masa_grasa"],
        kg_masa_grasa=datos["kg_masa_grasa"],
        kg_masa_libre_grasa=datos["kg_masa_libre_grasa"],
        clasificacion_imc=datos["clasificacion_imc"],
        clasificacion_icc=datos["clasificacion_icc"],
        clasificacion_grasa=datos["clasificacion_grasa"],
        recomendaciones=recomendaciones.texto_plano(preparado["recomendaciones"]),
    )
    sesion.add(resultado)
    sesion.commit()

    preparado["evaluado_id"] = evaluado.id
    preparado["evaluacion_id"] = evaluacion.id
    return preparado


def obtener_ficha(evaluacion_id: int, sesion: Session) -> Optional[dict[str, Any]]:
    evaluacion = sesion.get(Evaluacion, evaluacion_id)
    if evaluacion is None:
        return None
    evaluado = sesion.get(Evaluado, evaluacion.evaluado_id)
    resultado = sesion.exec(
        select(Resultado).where(Resultado.evaluacion_id == evaluacion_id)
    ).first()
    pliegues = sesion.exec(select(Pliegue).where(Pliegue.evaluacion_id == evaluacion_id)).all()
    config = sesion.get(ConfiguracionEvaluador, 1)
    return {
        "evaluacion": evaluacion,
        "evaluado": evaluado,
        "resultado": resultado,
        "pliegues": pliegues,
        "config": config,
    }


def historial(evaluado_id: int, sesion: Session) -> list[dict[str, Any]]:
    evaluaciones = sesion.exec(
        select(Evaluacion)
        .where(Evaluacion.evaluado_id == evaluado_id)
        .order_by(Evaluacion.fecha_evaluacion.desc())
    ).all()
    fichas = []
    for evaluacion in evaluaciones:
        resultado = sesion.exec(
            select(Resultado).where(Resultado.evaluacion_id == evaluacion.id)
        ).first()
        fichas.append({"evaluacion": evaluacion, "resultado": resultado})
    return fichas


def buscar_evaluados(termino: str, sesion: Session, limite: int = 30) -> list[Evaluado]:
    consulta = select(Evaluado).order_by(Evaluado.fecha_registro.desc())
    evaluados = sesion.exec(consulta).all()
    if not termino:
        return evaluados[:limite]
    buscado = termino.lower().strip()
    filtrados = [
        e for e in evaluados
        if buscado in e.nombre_completo.lower() or buscado in e.rut_id.lower()
    ]
    return filtrados[:limite]


def resumen_panel(sesion: Session) -> dict[str, Any]:
    evaluados = sesion.exec(select(Evaluado)).all()
    evaluaciones = sesion.exec(
        select(Evaluacion).order_by(Evaluacion.fecha_evaluacion.desc()).limit(6)
    ).all()
    recientes = []
    for evaluacion in evaluaciones:
        evaluado = sesion.get(Evaluado, evaluacion.evaluado_id)
        resultado = sesion.exec(
            select(Resultado).where(Resultado.evaluacion_id == evaluacion.id)
        ).first()
        recientes.append({"evaluacion": evaluacion, "evaluado": evaluado, "resultado": resultado})
    return {
        "total_evaluados": len(evaluados),
        "total_evaluaciones": len(sesion.exec(select(Evaluacion)).all()),
        "recientes": recientes,
        "hoy": datetime.now(),
    }
