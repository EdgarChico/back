def evaluar_combinaciones(sintomas):

    nombres = list(sintomas.keys())
    severidades = sintomas

    if (
        "Dolor de cabeza fuerte" in nombres and
        "Luces o destellos en la vista" in nombres
    ):
        return True, "Preeclampsia severa (cefalea + destellos)"

    if (
        "Dolor de cabeza fuerte" in nombres and
        "Dolor en la boca del estómago" in nombres
    ):
        return True, "Preeclampsia severa (cefalea + epigastrio)"

    if (
        "Dolor en la boca del estómago" in nombres and
        "Luces o destellos en la vista" in nombres
    ):
        return True, "Preeclampsia severa (epigastrio + destellos)"

    if (
        "Mi presión está un poco alta" in nombres and
        ("Dolor de cabeza fuerte" in nombres or "Zumbido en los oídos" in nombres)
    ):
        return True, "Síndrome hipertensivo grave (presión + síntomas neurológicos)"

    if (
        "Temperatura alta (38.1–39.4°C)" in nombres and
        ("Vómito" in nombres or "Mareo" in nombres or "Dolor abdominal" in nombres)
    ):
        return True, "Sospecha de sepsis (fiebre + síntomas sistémicos)"

    if (
        "Temperatura un poco alta (37.5–38°C)" in nombres and
        "Dolor abdominal" in nombres and severidades["Dolor abdominal"] >= 2
    ):
        return True, "Infección materna moderada-grave"

    if (
        ("Sale un poco de líquido" in nombres or
         "Sale algo de líquido" in nombres or
         "Sale mucho líquido" in nombres)
        and
        ("Temperatura alta (38.1–39.4°C)" in nombres or
         "Temperatura un poco alta (37.5–38°C)" in nombres)
    ):
        return True, "Ruptura de membranas con fiebre (riesgo de corioamnionitis)"

    if (
        "Tengo contracciones regulares" in nombres and
        ("Estoy sangrando" in nombres or "Sale un poco de líquido" in nombres)
    ):
        return True, "Posible trabajo de parto prematuro"

    if (
        "Tengo contracciones dolorosas" in nombres and
        ("Estoy sangrando" in nombres or 
         "Tengo un ligero sangrado" in nombres or 
         "Sale un poco de líquido" in nombres)
    ):
        return True, "Trabajo de parto activo"

    if (
        "Dolor abdominal" in nombres and
        ("Estoy sangrando" in nombres or "Tengo un ligero sangrado" in nombres)
    ):
        return True, "Sospecha de desprendimiento de placenta"

    return False, None
