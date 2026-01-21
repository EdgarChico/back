import re

def palabra_exacta(texto, patron):
    """Evita coincidencias parciales: eclampsia ≠ preeclampsia"""
    return re.search(rf"\b{patron}\b", texto) is not None


def asignar_prioridad(motivo):

    if not motivo:
        return {"valor": 50, "descripcion": "Sin motivo definido"}

    texto = motivo.lower()

    if any(p in texto for p in [
        "corioamnionitis",
        "líquido + fiebre",
        "líquido con fiebre",
        "ruptura de membranas con fiebre"
    ]):
        return {"valor": 9, "descripcion": "Riesgo de corioamnionitis (líquido + fiebre)"}

    if (
        palabra_exacta(texto, "eclampsia") or
        "convulsion" in texto or
        "convulsión" in texto or
        "compromiso neurológico" in texto or
        "estado mental" in texto or
        "pérdida de conciencia" in texto or
        "coma" in texto
    ):
        return {"valor": 1, "descripcion": "Riesgo vital materno inmediato"}

    if any(p in texto for p in [
        "hemorragia obstétrica severa",
        "sangrando mucho",
        "sangrado abundante",
        "hemorragia grave"
    ]):
        return {"valor": 2, "descripcion": "Hemorragia obstétrica severa"}

    if any(p in texto for p in [
        "insuficiencia respiratoria",
        "dificultad para respirar",
        "respiración muy rápida",
        "respiración muy lenta",
    ]):
        return {"valor": 3, "descripcion": "Insuficiencia respiratoria severa"}

    if (
        "dolor torácico" in texto or
        "dolor de pecho" in texto or
        "dolor en el pecho" in texto or
        "pecho" in texto
    ):
        return {"valor": 4, "descripcion": "Dolor torácico severo"}

    if any(p in texto for p in [
        "sepsis materna severa",
        "sepsis",
        "fiebre muy alta",
    ]):
        return {"valor": 5, "descripcion": "Sepsis materna severa"}

    if "no siento que mi bebé" in texto or "ausencia de movimientos" in texto:
        return {"valor": 6, "descripcion": "Ausencia total de movimientos fetales"}

    if "preeclampsia severa" in texto and "destello" in texto:
        return {"valor": 7, "descripcion": "Preeclampsia severa (cefalea + destellos)"}

    if any(p in texto for p in [
        "epigastr",
        "boca del estómago",
        "epigástrico"
    ]):
        return {"valor": 8, "descripcion": "Preeclampsia severa con dolor epigástrico"}


    if "trabajo de parto" in texto or "contracciones" in texto:
        return {"valor": 10, "descripcion": "Trabajo de parto prematuro / activo"}

    if "infección materna moderada-grave" in texto or (
        "fiebre" in texto and "dolor abdominal" in texto
    ):
        return {"valor": 12, "descripcion": "Infección materna moderada-grave"}

    if "muy poquito" in texto or "disminuido" in texto:
        return {"valor": 20, "descripcion": "Movimiento fetal disminuido"}

    if "presión" in texto and "alta" in texto:
        return {"valor": 22, "descripcion": "Hipertensión moderada"}

    if "edema" in texto or "hinchazón" in texto:
        return {"valor": 30, "descripcion": "Sospecha de preeclampsia leve"}

    return {"valor": 40, "descripcion": "Emergencia obstétrica no crítica"}
