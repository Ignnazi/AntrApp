from .ecuaciones import ResultadoCalculo

MENSAJES_IMC = {
    "Bajo peso": (
        "Tu índice de masa corporal está por debajo del rango de referencia. "
        "Un acompañamiento nutricional ayuda a recuperar masa de forma saludable."
    ),
    "Rango normal": (
        "Tu índice de masa corporal está dentro del rango de referencia. "
        "Mantener la constancia en el entrenamiento y la alimentación sostiene este resultado."
    ),
    "Sobrepeso": (
        "Tu índice de masa corporal está por sobre el rango de referencia. "
        "Combinar actividad física regular con una alimentación ordenada es el camino más sostenible."
    ),
    "Obesidad": (
        "Tu índice de masa corporal se ubica en un rango elevado. "
        "Conviene una evaluación profesional integral para definir un plan gradual y seguro."
    ),
}

MENSAJES_ICC = {
    "Rango esperado": (
        "La relación cintura-cadera se mantiene en un rango esperado, "
        "lo que sugiere una distribución de grasa sin alerta por este indicador."
    ),
    "Riesgo elevado": (
        "La relación cintura-cadera es elevada. La acumulación de grasa abdominal "
        "se asocia a mayor riesgo metabólico, por lo que conviene priorizar actividad aeróbica "
        "y control periódico."
    ),
}

MENSAJES_GRASA = {
    "Esencial": (
        "El porcentaje de grasa se sitúa en el rango esencial. "
        "Niveles demasiado bajos pueden afectar funciones hormonales y de recuperación."
    ),
    "Atlético": (
        "El porcentaje de grasa se ubica en un rango atlético: buena señal de composición corporal "
        "para el rendimiento y la salud."
    ),
    "Aceptable": (
        "El porcentaje de grasa está en un rango aceptable. "
        "Sostener el entrenamiento y el descanso mantiene esta composición en el tiempo."
    ),
    "Elevado": (
        "El porcentaje de grasa está por sobre el rango aceptable. "
        "Incrementar el gasto calórico diario y ordenar la alimentación produce mejoras medibles en pocas semanas."
    ),
    "Muy elevado": (
        "El porcentaje de grasa es elevado. Se recomienda un plan progresivo supervisado, "
        "con metas semanales pequeñas y medibles."
    ),
}

CIERRE = (
    "Este informe entrega información educativa sobre tu composición corporal. "
    "No constituye diagnóstico médico ni reemplaza la evaluación de un profesional de la salud."
)


def generar(resultado: ResultadoCalculo) -> list[str]:
    bloques: list[str] = []

    imc = MENSAJES_IMC.get(resultado.clasificacion_imc)
    if imc:
        bloques.append(f"Índice de masa corporal ({resultado.imc}): {imc}")

    icc = MENSAJES_ICC.get(resultado.clasificacion_icc)
    if icc:
        bloques.append(f"Relación cintura-cadera ({resultado.icc}): {icc}")

    if resultado.pct_masa_grasa is not None:
        grasa = MENSAJES_GRASA.get(resultado.clasificacion_grasa)
        if grasa:
            bloques.append(f"Porcentaje de grasa ({resultado.pct_masa_grasa}%): {grasa}")

    bloques.append(
        "Hábitos generales: mantén una hidratación constante, duerme entre 7 y 8 horas "
        "y registra tus controles cada 4 a 6 semanas para observar la evolución real."
    )
    bloques.append(CIERRE)
    return bloques


def texto_plano(bloques: list[str]) -> str:
    return "\n\n".join(bloques)
