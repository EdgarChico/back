from motor.utils.normalizacion import normalizar_sintomas, normalizar_enfermedades
from motor.reglas.reglas_individuales import evaluar_individuales
from motor.reglas.reglas_combinaciones import evaluar_combinaciones
from motor.reglas.reglas_prioridad import asignar_prioridad
from motor.ml.vectorizador import vectorizar
from motor.ml.modelo_ml import evaluar_ml

def evaluar_triaje(data):
    curp = data["curp"]
    sintomas_originales = data["sintomas"]
    clinicos = data["clinicos"]
    enfermedades_originales = data.get("enfermedades", {})

    sintomas = normalizar_sintomas(sintomas_originales)
    enfermedades = normalizar_enfermedades(enfermedades_originales)

    # =========================
    # 1️⃣ REGLAS INDIVIDUALES
    # =========================
    rojo, razon = evaluar_individuales(sintomas)
    if rojo:
        prioridad = asignar_prioridad(razon)
        return _respuesta(curp, "rojo", razon, 3, prioridad["valor"])

    # =========================
    # 2️⃣ REGLAS COMBINADAS
    # =========================
    rojo, razon = evaluar_combinaciones(sintomas)
    if rojo:
        prioridad = asignar_prioridad(razon)
        return _respuesta(curp, "rojo", razon, 3, prioridad["valor"])

    # =========================
    # 3️⃣ ENFERMEDADES CRÓNICAS
    # =========================
    for enf, gravedad in enfermedades.items():
        if gravedad == 3:
            razon = f"Condición crónica grave: {enf}"
            return _respuesta(curp, "rojo", razon, 3, 50)

    # =========================
    # 4️⃣ MACHINE LEARNING
    # =========================
    vector = vectorizar(sintomas, clinicos)
    pred, _ = evaluar_ml(vector)

    if pred == 2:
        return _respuesta(curp, "amarillo", "Clasificación ML amarilla", 2, 20)

    return _respuesta(curp, "verde", "Clasificación ML verde", 1, 5)


def _respuesta(curp, color, razon, prioridad, prioridad_interna):
    return {
        "curp": curp,
        "triaje": color,
        "razon": razon,
        "prioridad": prioridad,
        "prioridad_interna": prioridad_interna,
    }
