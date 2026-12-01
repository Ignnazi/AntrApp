SITIOS_PLIEGUE: dict[str, dict[str, str]] = {
    "tricipital": {
        "nombre": "Tricipital",
        "zona": "Brazo",
        "indicacion": "Pliegue vertical en la cara posterior del brazo, punto medio entre acromion y olécranon.",
    },
    "subescapular": {
        "nombre": "Subescapular",
        "zona": "Espalda",
        "indicacion": "Pliegue oblicuo descendente bajo el ángulo inferior de la escápula.",
    },
    "suprailiaco": {
        "nombre": "Suprailíaco",
        "zona": "Tronco",
        "indicacion": "Pliegue oblicuo sobre la cresta ilíaca, en la línea axilar media.",
    },
    "abdominal": {
        "nombre": "Abdominal",
        "zona": "Tronco",
        "indicacion": "Pliegue vertical a 5 cm del ombligo, sobre el lado derecho.",
    },
    "biceps": {
        "nombre": "Bíceps",
        "zona": "Brazo",
        "indicacion": "Pliegue vertical en la cara anterior del brazo, a la altura del punto medio.",
    },
    "cresta_iliaca": {
        "nombre": "Cresta ilíaca",
        "zona": "Tronco",
        "indicacion": "Pliegue sobre la cresta ilíaca en la línea axilar media (sitio ISAK).",
    },
    "muslo_medio": {
        "nombre": "Muslo medio",
        "zona": "Pierna",
        "indicacion": "Pliegue vertical en la cara anterior del muslo, a la altura del punto medio.",
    },
    "pantorrilla": {
        "nombre": "Pantorrilla",
        "zona": "Pierna",
        "indicacion": "Pliegue vertical en la cara medial de la pantorrilla, a máxima circunferencia.",
    },
}

FAULKNER_SITIOS = ("tricipital", "subescapular", "suprailiaco", "abdominal")
DW_SITIOS = ("biceps", "tricipital", "subescapular", "suprailiaco")

ECUACIONES: dict[str, dict] = {
    "auto": {
        "nombre": "Automática",
        "descripcion": "Usa Durnin-Womersley si se midió el bíceps; si no, Faulkner.",
        "sitios": (),
    },
    "faulkner": {
        "nombre": "Faulkner (1986)",
        "descripcion": "Cuatro pliegues: tricipital, subescapular, suprailíaco y abdominal.",
        "sitios": FAULKNER_SITIOS,
    },
    "durnin_womersley": {
        "nombre": "Durnin-Womersley (1974)",
        "descripcion": "Cuatro pliegues: bíceps, tricipital, subescapular y suprailíaco.",
        "sitios": DW_SITIOS,
    },
}

RANGOS: dict[str, tuple[float, float]] = {
    "peso_kg": (20.0, 300.0),
    "talla_m": (1.00, 2.50),
    "perimetro_cintura_cm": (30.0, 200.0),
    "perimetro_cadera_cm": (30.0, 200.0),
    "perimetro_brazo_cm": (10.0, 70.0),
    "pliegue_mm": (1.0, 80.0),
}

RANGO_EDAD = (10, 100)

IMC_CORTES = (
    (18.5, "Bajo peso"),
    (25.0, "Rango normal"),
    (30.0, "Sobrepeso"),
    (float("inf"), "Obesidad"),
)

ICC_UMBRAL = {"M": 0.90, "F": 0.85}

GRASA_REFERENCIA = {
    "M": (
        (6.0, "Esencial"),
        (14.0, "Atlético"),
        (18.0, "Aceptable"),
        (25.0, "Elevado"),
        (float("inf"), "Muy elevado"),
    ),
    "F": (
        (14.0, "Esencial"),
        (21.0, "Atlético"),
        (25.0, "Aceptable"),
        (32.0, "Elevado"),
        (float("inf"), "Muy elevado"),
    ),
}
