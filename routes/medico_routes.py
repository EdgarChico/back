from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import and_

from datetime import datetime

from models import db
from models.emergencia import Emergencia
from models.embarazada import Embarazada
from models.persona import Persona
from models.medico import Medico
from models.medicodisponi import MedicoDisponi
from models.sintoma import Sintoma
from models.emergencia_sintoma import EmergenciaSintoma
from models.asignaunidad import AsignaUnidad
from models.horarioexcepcional import HorarioExcepcional
from models.detalle_horario import DetalleHorario
from models.unidadmedica import UnidadMedica
medico_bp = Blueprint("medico_bp", __name__)

# ======================================================
# ✅ ACEPTAR EMERGENCIA
# ======================================================
@medico_bp.route("/medico/emergencias/<int:id_emergencia>/aceptar", methods=["POST"])
@jwt_required()
def aceptar_emergencia(id_emergencia):
    curp = get_jwt_identity()

    emergencia = (
        Emergencia.query
        .filter(
            Emergencia.id == id_emergencia,
            Emergencia.estado == "Medico_asignado",
            Emergencia.medicoasignado == curp
        )
        .with_for_update()
        .first()
    )

    if not emergencia:
        return jsonify({"error": "Emergencia no válida o ya tomada"}), 409

    emergencia.estado = "Aceptado"
    emergencia.aceptacion = db.func.now()

    dispo = MedicoDisponi.query.filter_by(curp=curp).first()
    if not dispo:
        return jsonify({"error": "Médico sin registro de disponibilidad"}), 409

    dispo.estado = "Ocupado"
    dispo.pacientesactuales += 1
    dispo.fechahora = db.func.now()

    db.session.commit()
    return jsonify({"message": "Emergencia aceptada"}), 200


# ======================================================
# 🔒 CERRAR EMERGENCIA (GUARDA RAZÓN + OBSERVACIONES)
# ======================================================
@medico_bp.route("/medico/emergencias/<int:id_emergencia>/cerrar", methods=["POST"])
@jwt_required()
def cerrar_emergencia(id_emergencia):
    curp = get_jwt_identity()
    data = request.get_json(silent=True) or {}

    print("\n================= 🔒 CIERRE DE EMERGENCIA =================")
    print(f"👤 Médico CURP: {curp}")
    print(f"🆔 Emergencia ID: {id_emergencia}")
    print(f"📥 Payload recibido: {data}")

    # --------------------------------------------------
    # 1️⃣ VALIDAR EMERGENCIA
    # --------------------------------------------------
    emergencia = Emergencia.query.filter_by(
        id=id_emergencia,
        medicoasignado=curp
    ).first()

    if not emergencia:
        print("❌ Emergencia no encontrada o no asignada al médico")
        return jsonify({
            "ok": False,
            "mensaje": "No se puede cerrar la emergencia."
        }), 404

    # --------------------------------------------------
    # 2️⃣ GUARDAR RAZÓN CLÍNICA (ion-select)
    # --------------------------------------------------
    razon = data.get("razon")
    if razon:
        emergencia.razon = razon
        print(f"🧠 Razón clínica guardada: {razon}")

    # --------------------------------------------------
    # 3️⃣ GUARDAR OBSERVACIONES MÉDICAS (textarea)
    # --------------------------------------------------
    observaciones = data.get("observaciones")
    if observaciones:
        emergencia.observacionesmedico = observaciones
        print("📝 Observaciones médicas guardadas")

    # --------------------------------------------------
    # 4️⃣ CERRAR EMERGENCIA
    # --------------------------------------------------
    emergencia.estado = "Cerrado"
    emergencia.cierre = db.func.now()
    print("✅ Emergencia marcada como CERRADA")

    # --------------------------------------------------
    # 5️⃣ LIBERAR MÉDICO
    # --------------------------------------------------
    dispo = MedicoDisponi.query.filter_by(curp=curp).first()
    if dispo:
        dispo.capacpacientes = 0
        dispo.estado = "Disponible"
        dispo.fechahora = db.func.now()

    # --------------------------------------------------
    # 6️⃣ LIBERAR UNIDAD MÉDICA
    # --------------------------------------------------
    if emergencia.unidaddestino:
        unidad = UnidadMedica.query.filter_by(
            clave=emergencia.unidaddestino
        ).first()
        if unidad:
            unidad.ocupacionactual = max(0, unidad.ocupacionactual - 1)

    # --------------------------------------------------
    # 7️⃣ COMMIT FINAL
    # --------------------------------------------------
    db.session.commit()

    print("🎉 Emergencia cerrada correctamente")
    print("========================================================\n")

    return jsonify({
        "ok": True,
        "mensaje": "Emergencia cerrada correctamente."
    }), 200



# ======================================================
# 🔄 CAMBIAR ESTADO MANUAL DEL MÉDICO (FIX DEFINITIVO)
# ======================================================
@medico_bp.route("/medico/ocupado", methods=["POST"])
@jwt_required()
def cambiar_estado_disponibilidad():
    from datetime import datetime

    curp = get_jwt_identity()
    data = request.get_json() or {}

    estado_solicitado = data.get("estado")

    if estado_solicitado not in ["Disponible", "Ocupado", "Fuera de servicio"]:
        return jsonify({
            "ok": False,
            "mensaje": "Estado inválido."
        }), 200

    dispo = MedicoDisponi.query.filter_by(curp=curp).first()
    if not dispo:
        return jsonify({
            "ok": False,
            "mensaje": "No se encontró tu registro de disponibilidad."
        }), 200

    # ==================================================
    # 🚨 BLOQUEO: EMERGENCIA ACTIVA
    # ==================================================
    if dispo.capacpacientes == 1:
        return jsonify({
            "ok": False,
            "mensaje": "Tienes una emergencia activa."
        }), 200

    # ==================================================
    # 📌 ASIGNACIÓN ACTIVA
    # ==================================================
    asignacion = AsignaUnidad.query.filter_by(
        asignado=curp,
        activa=True
    ).first()

    if not asignacion:
        # 🔥 SIN ASIGNACIÓN → FUERA DE SERVICIO
        dispo.estado = "Fuera de servicio"
        dispo.capacpacientes = 0
        dispo.fechahora = db.func.now()
        db.session.commit()

        return jsonify({
            "ok": False,
            "mensaje": "No tienes una asignación activa.",
            "estado": dispo.estado
        }), 200

    # ==================================================
    # 🕒 FECHA Y HORA ACTUAL
    # ==================================================
    ahora = datetime.now()
    hora_actual = ahora.time()

    DIAS_MAP = {
        "Monday": "Lunes",
        "Tuesday": "Martes",
        "Wednesday": "Miércoles",
        "Thursday": "Jueves",
        "Friday": "Viernes",
        "Saturday": "Sábado",
        "Sunday": "Domingo"
    }

    dia = DIAS_MAP.get(ahora.strftime("%A"))

    # ==================================================
    # ⛔ EXCEPCIÓN DE HORARIO (VACACIONES / PERMISO)
    # ==================================================
    excepcion = HorarioExcepcional.query.filter(
        HorarioExcepcional.curpusuario == curp,
        HorarioExcepcional.aprobado.is_(True),
        HorarioExcepcional.feinicio <= ahora.date(),
        HorarioExcepcional.fefin >= ahora.date()
    ).first()

    if excepcion:
        dispo.estado = "Fuera de servicio"
        dispo.capacpacientes = 0
        dispo.fechahora = db.func.now()
        db.session.commit()

        return jsonify({
            "ok": False,
            "mensaje": "Tienes una excepción de horario activa.",
            "estado": dispo.estado
        }), 200

    # ==================================================
    # 🕒 HORARIO LABORAL
    # ==================================================
    horarios = DetalleHorario.query.filter_by(
        asignacion_id=asignacion.id,
        diasemana=dia
    ).all()

    dentro_horario = False

    for h in horarios:
        if h.horaini <= h.horafin:
            if h.horaini <= hora_actual <= h.horafin:
                dentro_horario = True
        else:
            # Cruce de medianoche
            if hora_actual >= h.horaini or hora_actual <= h.horafin:
                dentro_horario = True

    if not dentro_horario:
        # 🔥 FUERA DE HORARIO → SE FUERZA ESTADO
        dispo.estado = "Fuera de servicio"
        dispo.capacpacientes = 0
        dispo.fechahora = db.func.now()
        db.session.commit()

        return jsonify({
            "ok": False,
            "mensaje": "Fuera de tu horario laboral.",
            "estado": dispo.estado
        }), 200

    # ==================================================
    # ✅ CAMBIO MANUAL PERMITIDO
    # ==================================================
    dispo.estado = estado_solicitado
    dispo.fechahora = db.func.now()
    db.session.commit()

    return jsonify({
        "ok": True,
        "estado": dispo.estado
    }), 200


# ======================================================
# 🔍 ESTADO ACTUAL DEL MÉDICO
# ======================================================
@medico_bp.route("/medico/estado", methods=["GET"])
@jwt_required()
def obtener_estado_medico():
    curp = get_jwt_identity()

    dispo = MedicoDisponi.query.filter_by(curp=curp).first()
    if not dispo:
        return jsonify({"estado": "Fuera de servicio"}), 200

    return jsonify({"estado": dispo.estado}), 200


# ======================================================
# 🚑 EMERGENCIA ACTIVA DEL MÉDICO (TODOS MENOS CERRADO)
# ======================================================
@medico_bp.route("/medico/emergencias/activa", methods=["GET"])
@jwt_required()
def emergencia_activa_medico():
    curp = get_jwt_identity()

    emergencia = (
        db.session.query(Emergencia, Embarazada, Persona)
        .join(Embarazada, Embarazada.curp == Emergencia.embarazada)
        .join(Persona, Persona.curp == Embarazada.curp)
        .filter(
            Emergencia.medicoasignado == curp,
            Emergencia.estado != "Cerrado"
        )
        .order_by(Emergencia.fechaini.asc())
        .first()
    )

    if not emergencia:
        return jsonify(None), 200

    e, emb, p = emergencia

    return jsonify({
        "id": e.id,
        "estado": e.estado,
        "nombre": f"{p.nombre} {p.app} {p.apm}",
        "riesgo": emb.riesgo,
        "triaje": e.niveltriage
    }), 200


# ======================================================
# 📄 DETALLE DE EMERGENCIA PARA MÉDICO (FIX DEFINITIVO)
# ======================================================
@medico_bp.route("/medico/emergencias/<int:id_emergencia>/detalle", methods=["GET"])
@jwt_required()
def detalle_emergencia_medico(id_emergencia):
    curp = get_jwt_identity()

    print("\n================= 📄 DETALLE EMERGENCIA MÉDICO =================")
    print(f"👤 Médico CURP: {curp}")
    print(f"🆔 Emergencia ID: {id_emergencia}")

    data = (
        db.session.query(Emergencia, Embarazada, Persona)
        .join(Embarazada, Embarazada.curp == Emergencia.embarazada)
        .join(Persona, Persona.curp == Embarazada.curp)
        .filter(
            Emergencia.id == id_emergencia,
            Emergencia.medicoasignado == curp,
            Emergencia.estado != "Cerrado"
        )
        .first()
    )

    if not data:
        print("❌ Emergencia no encontrada o no asignada")
        return jsonify({"error": "Emergencia no encontrada"}), 404

    e, emb, p = data

    sintomas = (
        db.session.query(Sintoma, EmergenciaSintoma)
        .join(EmergenciaSintoma, EmergenciaSintoma.idsintoma == Sintoma.id)
        .filter(EmergenciaSintoma.idemergencia == e.id)
        .all()
    )

    print("✅ Emergencia encontrada")
    print("============================================================\n")

    return jsonify({
        "id": e.id,
        "estado": e.estado,
        "niveltriage": e.niveltriage,
        "razon": e.razon,
        "razon_motor": e.razon_motor,

        "embarazada": {
            "curp": emb.curp,
            "nombre": p.nombre,
            "app": p.app,
            "apm": p.apm,
            "semanagestacion": emb.semanagestacion,
            "trimestre": emb.trimestre,
            "numeroembarazo": emb.numeroembarazo,
            "gposanguineo": emb.gposanguineo,
        },

        "sintomas": [
            {
                "id": s.id,
                "nombre": s.nombre,
                "descripcion": s.descripcion,
                "gravedad_base": s.gravedad_base
               
            }
            for s, es in sintomas
        ]
    }), 200



# ======================================================
# 👨‍⚕️ PERFIL MÉDICO
# ======================================================
@medico_bp.route("/medico/perfil", methods=["GET"])
@jwt_required()
def perfil_medico():
    curp = get_jwt_identity()

    medico = (
        db.session.query(Medico, Persona)
        .join(Persona, Persona.curp == Medico.curp)
        .filter(Medico.curp == curp)
        .first()
    )

    if not medico:
        return jsonify({"error": "Médico no encontrado"}), 404

    m, p = medico
    return jsonify({
        "curp": p.curp,
        "nombre": p.nombre,
        "app": p.app,
        "apm": p.apm
    }), 200

# ======================================================
# 📚 HISTORIAL DE EMERGENCIAS CERRADAS DEL MÉDICO (HOY)
# ======================================================
@medico_bp.route("/medico/emergencias/cerradas", methods=["GET"])
@jwt_required()
def historial_emergencias_cerradas():
    from datetime import date

    curp = get_jwt_identity()

    print("\n================= 📚 HISTORIAL MÉDICO =================")
    print(f"👤 Médico CURP: {curp}")

    hoy = date.today()

    emergencias = (
        db.session.query(Emergencia, Embarazada, Persona)
        .join(Embarazada, Embarazada.curp == Emergencia.embarazada)
        .join(Persona, Persona.curp == Embarazada.curp)
        .filter(
            Emergencia.medicoasignado == curp,
            Emergencia.estado == "Cerrado",
            Emergencia.cierre.isnot(None),
            db.func.date(Emergencia.cierre) == hoy
        )
        .order_by(Emergencia.cierre.desc())
        .all()
    )

    print(f"📊 Emergencias cerradas HOY: {len(emergencias)}")

    resultado = [
        {
            "id": e.id,
            "nombre": f"{p.nombre} {p.app} {p.apm}",
            "riesgo": emb.riesgo,
            "fecha": e.cierre.isoformat()
        }
        for e, emb, p in emergencias
    ]

    print("=======================================================\n")

    return jsonify(resultado), 200


# ======================================================
# 📄 DETALLE DE EMERGENCIA CERRADA (HISTORIAL)
# ======================================================
@medico_bp.route("/medico/emergencias/<int:id_emergencia>/cerrada", methods=["GET"])
@jwt_required()
def detalle_emergencia_cerrada(id_emergencia):
    curp = get_jwt_identity()

    print("\n================= 📄 DETALLE EMERGENCIA CERRADA =================")
    print(f"👤 Médico CURP: {curp}")
    print(f"🆔 Emergencia ID: {id_emergencia}")

    data = (
        db.session.query(Emergencia, Embarazada, Persona)
        .join(Embarazada, Embarazada.curp == Emergencia.embarazada)
        .join(Persona, Persona.curp == Embarazada.curp)
        .filter(
            Emergencia.id == id_emergencia,
            Emergencia.medicoasignado == curp,
            Emergencia.estado == "Cerrado"
        )
        .first()
    )

    if not data:
        print("❌ Emergencia cerrada no encontrada")
        return jsonify({"error": "Emergencia cerrada no encontrada"}), 404

    e, emb, p = data

    sintomas = (
        db.session.query(Sintoma)
        .join(EmergenciaSintoma, EmergenciaSintoma.idsintoma == Sintoma.id)
        .filter(EmergenciaSintoma.idemergencia == e.id)
        .all()
    )

    print("✅ Detalle de emergencia cerrada enviado")
    print("===============================================================\n")

    return jsonify({
        "id": e.id,
        "estado": e.estado,
        "niveltriage": e.niveltriage,
        "fecha_cierre": e.cierre,

        "embarazada": {
            "curp": emb.curp,
            "nombre": p.nombre,
            "app": p.app,
            "apm": p.apm,
            "semanagestacion": emb.semanagestacion,
            "trimestre": emb.trimestre,
            "numeroembarazo": emb.numeroembarazo,
            "gposanguineo": emb.gposanguineo,
            "riesgo": emb.riesgo
        },

        "sintomas": [
            {
                "id": s.id,
                "nombre": s.nombre,
                "descripcion": s.descripcion,
                "gravedad_base": s.gravedad_base
            }
            for s in sintomas
        ],

        "observaciones": e.observacionesmedico,
        "razon_motor": e.razon_motor,
        "razon": e.razon,
        "prioridad_interna": e.prioridad_interna
    }), 200

