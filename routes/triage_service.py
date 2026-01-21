# routes/triage_service.py
from datetime import datetime
from models import db
from models.embarazada import Embarazada
from models.sintoma import Sintoma
from models.emergencia import Emergencia
from models.emergencia_sintoma import EmergenciaSintoma


def calcular_triage(data):
    """
    Calcula el nivel de triaje obstétrico según la severidad de síntomas.
    Guarda automáticamente la emergencia y los síntomas asociados.
    """

    resultado = {
        "nivel_triage": None,
        "riesgo": None,
        "puntaje_total": 0,
        "embarazada": None,
        "emergencia_id": None,
        "error": None
    }

    try:
        curp = data.get("embarazada_curp")
        sintomas = data.get("sintomas", [])

        embarazada = Embarazada.query.filter_by(curp=curp).first()
        if not embarazada:
            resultado["error"] = "Embarazada no encontrada."
            return resultado

        # Calcular puntaje total
        puntaje_total = sum(
            s.get("severidad", 0)
            for s in sintomas
            if isinstance(s.get("severidad"), (int, float))
        )
        resultado["puntaje_total"] = puntaje_total

        # Determinar nivel de triage
        if puntaje_total >= 7:
            nivel = 3
            color = "Rojo"
            riesgo = "Alto"
        elif puntaje_total >= 4:
            nivel = 2
            color = "Naranja"
            riesgo = "Medio"
        else:
            nivel = 1
            color = "Verde"
            riesgo = "Bajo"

        resultado["nivel_triage"] = color
        resultado["riesgo"] = riesgo

        # rear la emergencia
        emergencia = Emergencia(
            embarazada=curp,
            fechaini=datetime.utcnow().date(),
            horaini=datetime.utcnow().time(),
            niveltriage=nivel,
            directexto="Generada automáticamente por triaje",
            estado="Iniciado"
        )
        db.session.add(emergencia)
        db.session.commit()

        resultado["emergencia_id"] = emergencia.id

        # sociar síntomas
        for item in sintomas:
            sintoma = Sintoma.query.get(item.get("sintoma_id"))
            if sintoma:
                em_sintoma = EmergenciaSintoma(
                    idemergencia=emergencia.id,
                    idsintoma=sintoma.id,
                    severidad=item.get("severidad"),
                    horainicio=datetime.utcnow().time()
                )
                db.session.add(em_sintoma)

        db.session.commit()

        return resultado

    except Exception as e:
        db.session.rollback()
        resultado["error"] = str(e)
        return resultado