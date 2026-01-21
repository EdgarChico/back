from models.embarazada import Embarazada

def validar_triaje_input(data):
    errores = {}

    curp = data.get("curp")
    embarazada = Embarazada.query.filter_by(curp=curp).first()
    if not embarazada:
        errores["curp"] = "Embarazada no encontrada."

    sintomas = data.get("sintomas")
    if not sintomas or not isinstance(sintomas, list):
        errores["sintomas"] = "Debe enviar síntomas."

    clinicos = data.get("clinicos", {})
    if "semanas" not in clinicos:
        clinicos["semanas"] = embarazada.semanas_gestacion

    if "embarazos_previos" not in clinicos:
        clinicos["embarazos_previos"] = embarazada.embarazos_previos

    data["clinicos"] = clinicos

    if errores:
        return False, errores
    return True, None
