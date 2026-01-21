import unicodedata
import difflib

GRAVEDAD_SINTOMAS = {
    "Estoy sangrando mucho": 3,
    "Estoy sangrando": 2,
    "Tengo un ligero sangrado": 1,

    "Sale líquido verde": 3,
    "Sale mucho líquido": 3,
    "Sale algo de líquido": 2,
    "Sale un poco de líquido": 1,

    "No siento que mi bebé se mueva": 3,
    "Mi bebé se mueve muy poquito": 2,
    "Mi bebé se mueve normal": 1,
    "Mi bebé se mueve mucho": 1,

    "Mi presión está muy alta": 3,
    "Mi presión está un poco alta": 2,
    "Mi presión está normal": 1,
    "Mi presión está baja": 2,

    "Temperatura muy alta (39.5°C o más)": 3,
    "Temperatura alta (38.1–39.4°C)": 2,
    "Temperatura un poco alta (37.5–38°C)": 1,
    "Temperatura muy baja (menos de 35°C)": 3,

    "Dificultad para respirar": 3,
    "Respiración muy rápida": 3,
    "Respiración muy lenta": 3,

    "Convulsiones": 3,
    "Pérdida de conciencia": 3,
    "Somnolencia extrema": 3,
    "Estoy confundida o desorientada": 3,

    "Tengo contracciones regulares": 2,
    "Tengo contracciones dolorosas": 2,

    "Me duele el pecho": 3,
    "Me duele mucho la espalda baja": 2,

    "Náuseas": 1,
    "Vómito": 2,
    "Mareo": 2,
    "Dolor abdominal": 2,
    "Hinchazón de pies o manos": 2,
    "Latidos rápidos del corazón": 2,
    "Latidos lentos del corazón": 2,
    "Dolor de cabeza fuerte": 2,
    "Dolor de cabeza leve": 1,
    "Zumbido en los oídos": 2,
    "Luces o destellos en la vista": 2,
    "Dolor en la boca del estómago": 2,
    "Pérdida de la visión": 3,
}

GRAVEDAD_ENFERMEDADES = {
    "Asma": 1,
    "Enfermedad celíaca": 1,
    "Trastornos de salud mental graves": 2,
    "Síndrome metabólico": 2,
    "Diabetes mellitus tipo 1": 2,
    "Diabetes mellitus tipo 2": 2,
    "Epilepsia": 2,
    "Enfermedad tiroidea": 2,
    "Obesidad mórbida": 2,
    "Artritis reumatoide": 2,
    "VIH/SIDA": 2,
    "Hepatitis crónica B o C": 2,
    "EPOC": 2,
    "Enfermedad inflamatoria intestinal": 2,
    "Hipertensión arterial crónica": 3,
    "Enfermedad renal crónica": 3,
    "Cardiopatías congénitas": 3,
    "Cardiopatías adquiridas": 3,
    "Lupus eritematoso sistémico": 3,
    "Síndrome antifosfolípido": 3,
    "Anemia de células falciformes": 3,
    "Fibrosis quística": 3,
    "Cáncer": 3,
    "Trombofilia": 3,
    "Hipertensión pulmonar": 3,
}


def limpiar(texto):
    if not isinstance(texto, str):
        return ""
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto.strip().lower()

CATALOGO_LIMPIO = {limpiar(k): k for k in GRAVEDAD_SINTOMAS}
CATALOGO_ENF_LIMPIO = {limpiar(k): k for k in GRAVEDAD_ENFERMEDADES}


def normalizar_sintomas(lista):
    resultado = {}

    for sint in lista:
        s_l = limpiar(sint)

       
        if s_l in CATALOGO_LIMPIO:
            original = CATALOGO_LIMPIO[s_l]
            resultado[original] = GRAVEDAD_SINTOMAS[original]
            continue

        
        match = difflib.get_close_matches(s_l, CATALOGO_LIMPIO.keys(), n=1, cutoff=0.90)
        if match:
            original = CATALOGO_LIMPIO[match[0]]
            resultado[original] = GRAVEDAD_SINTOMAS[original]

    return resultado


def normalizar_enfermedades(dic):
    resultado = {}

    for nombre, gravedad in dic.items():
        limpio = limpiar(nombre)

        if limpio in CATALOGO_ENF_LIMPIO:
            original = CATALOGO_ENF_LIMPIO[limpio]
            resultado[original] = GRAVEDAD_ENFERMEDADES[original]
            continue

        match = difflib.get_close_matches(limpio, CATALOGO_ENF_LIMPIO.keys(), n=1, cutoff=0.90)
        if match:
            original = CATALOGO_ENF_LIMPIO[match[0]]
            resultado[original] = GRAVEDAD_ENFERMEDADES[original]

    return resultado
