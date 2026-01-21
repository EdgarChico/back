def evaluar_individuales(sintomas):

    for nombre, gravedad in sintomas.items():

        if gravedad == 3 and nombre in [
            "Convulsiones",
            "Pérdida de conciencia",
            "Estoy confundida o desorientada",
            "Somnolencia extrema"
        ]:
            return True, "Compromiso neurológico severo"

        if gravedad == 3 and nombre in [
            "Dificultad para respirar",
            "Respiración muy rápida",
            "Respiración muy lenta",
        ]:
            return True, "Insuficiencia respiratoria severa"

        if gravedad == 3 and nombre == "Temperatura muy baja (menos de 35°C)":
            return True, "Hipotermia severa"

        if gravedad == 3 and nombre == "Temperatura muy alta (39.5°C o más)":
            return True, "Hipertermia severa"

        if gravedad == 3 and nombre == "Estoy sangrando mucho":
            return True, "Hemorragia obstétrica severa"

        if gravedad == 3 and nombre == "Sale líquido verde":
            return True, "Líquido meconial (sufrimiento fetal)"


        if gravedad == 3 and nombre == "No siento que mi bebé se mueva":
            return True, "Ausencia de movimientos fetales"

        if gravedad == 3 and nombre == "Me duele el pecho":
            return True, "Dolor torácico severo"

    return False, None
