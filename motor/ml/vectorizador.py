from motor.utils.normalizacion import limpiar

# =========================
# FEATURES DEL MODELO ML
# =========================
FEATURES = [
    "sangrado_ligero",
    "sangrado_moderado",
    "liquido_poco",
    "liquido_moderado",
    "mov_poco",
    "mov_normal",
    "presion_poco_alta",
    "presion_baja",
    "temp_un_poco_alta",
    "temp_alta",
    "nauseas",
    "mareo",
    "vomito",
    "dolor_abdominal",
    "hinchazon",
    "latidos_rapidos",
    "latidos_lentos",
    "dolor_cabeza_fuerte",
    "dolor_cabeza_leve",
    "zumbido",
    "destellos",
    "boca_del_estomago",
    "dolor_lumbar",
    "contracciones_regulares",
    "contracciones_dolorosas",
    "semanas",
    "embarazos_previos",
]

# =========================
# MAPEO TEXTO → FEATURE
# =========================
MAPEO_SINTOMAS = {
    "tengo un ligero sangrado": "sangrado_ligero",
    "estoy sangrando": "sangrado_moderado",

    "sale un poco de liquido": "liquido_poco",
    "sale algo de liquido": "liquido_moderado",

    "mi bebe se mueve muy poquito": "mov_poco",
    "mi bebe se mueve normal": "mov_normal",
    "mi bebe se mueve mucho": "mov_normal",

    "mi presion esta un poco alta": "presion_poco_alta",
    "mi presion esta baja": "presion_baja",

    "temperatura un poco alta": "temp_un_poco_alta",
    "temperatura alta": "temp_alta",

    "nauseas": "nauseas",
    "mareo": "mareo",
    "vomito": "vomito",
    "dolor abdominal": "dolor_abdominal",
    "hinchazon de pies o manos": "hinchazon",
    "latidos rapidos del corazon": "latidos_rapidos",
    "latidos lentos del corazon": "latidos_lentos",
    "dolor de cabeza fuerte": "dolor_cabeza_fuerte",
    "dolor de cabeza leve": "dolor_cabeza_leve",
    "zumbido en los oidos": "zumbido",
    "luces o destellos en la vista": "destellos",
    "dolor en la boca del estomago": "boca_del_estomago",

    "me duele mucho la espalda baja": "dolor_lumbar",

    "tengo contracciones regulares": "contracciones_regulares",
    "tengo contracciones dolorosas": "contracciones_dolorosas",
}

# =========================
# VECTORIZE
# =========================
def vectorizar(sintomas, clinicos):
    vector = [0] * len(FEATURES)

    for sintoma in sintomas.keys():
        limpio = limpiar(sintoma)
        if limpio in MAPEO_SINTOMAS:
            feature = MAPEO_SINTOMAS[limpio]
            idx = FEATURES.index(feature)
            vector[idx] = 1

    # Variables clínicas
    vector[FEATURES.index("semanas")] = clinicos.get("semanas", 0)
    vector[FEATURES.index("embarazos_previos")] = clinicos.get("embarazos_previos", 0)

    return vector
