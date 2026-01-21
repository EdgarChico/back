from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.orm import aliased
from datetime import date

from models import db
from models.emergencia import Emergencia
from models.embarazada import Embarazada
from models.persona import Persona
from models.medico import Medico
from models.sintoma import Sintoma
from models.emergencia_sintoma import EmergenciaSintoma
from models.unidadmedica import UnidadMedica
from models.asignaunidad import AsignaUnidad

recepcion_bp = Blueprint("recepcion_bp", __name__)

# =====================================================
# 🔧 OBTENER UNIDAD DE RECEPCIONISTA
# =====================================================
def obtener_unidad_recepcionista(curp):
    asignacion = (
        db.session.query(AsignaUnidad)
        .filter(
            AsignaUnidad.asignado == curp,
            AsignaUnidad.activa.is_(True)
        )
        .first()
    )
    return asignacion.cvunidad if asignacion else None


# =====================================================
# 👩‍💼 PERFIL
# =====================================================
@recepcion_bp.route("/recepcion/perfil", methods=["GET"])
@jwt_required()
def perfil_recepcionista():
    curp = get_jwt_identity()

    persona = Persona.query.filter_by(curp=curp, idrol=5).first()
    if not persona:
        return jsonify({"error": "Recepcionista no encontrada"}), 404

    return jsonify({
        "curp": persona.curp,
        "nombre": persona.nombre,
        "app": persona.app,
        "apm": persona.apm
    }), 200


# =====================================================
# 📋 EMERGENCIAS PENDIENTES
# =====================================================
@recepcion_bp.route("/recepcion/emergencias/pendientes", methods=["GET"])
@jwt_required()
def emergencias_pendientes():
    unidad = obtener_unidad_recepcionista(get_jwt_identity())
    if not unidad:
        return jsonify([]), 200

    emergencias = (
        db.session.query(Emergencia, Embarazada, Persona)
        .join(Embarazada, Embarazada.curp == Emergencia.embarazada)
        .join(Persona, Persona.curp == Embarazada.curp)
        .filter(
            Emergencia.unidaddestino == unidad,
            Emergencia.atencion.is_(None)
        )
        .order_by(Emergencia.fechaini.asc())
        .all()
    )

    return jsonify([
        {
            "id": e.id,
            "nombre": f"{p.nombre} {p.app} {p.apm}",
            "riesgo": emb.riesgo,
            "triaje": e.niveltriage
        }
        for e, emb, p in emergencias
    ]), 200


# =====================================================
# ✅ CONFIRMAR ATENCIÓN
# - SI ESTÁ CERRADA: solo registra atencion (si no existe)
# - SI NO ESTÁ CERRADA: registra atencion y cambia estado a Atendido
# =====================================================
@recepcion_bp.route(
    "/recepcion/emergencias/<int:id_emergencia>/confirmar",
    methods=["POST"]
)
@jwt_required()
def confirmar_atencion(id_emergencia):

    # 🔐 Obtener unidad de la recepcionista
    unidad = obtener_unidad_recepcionista(get_jwt_identity())
    if not unidad:
        return jsonify({"ok": False, "mensaje": "Unidad no válida"}), 403

    # 🔎 Buscar emergencia válida de su unidad
    emergencia = Emergencia.query.filter(
        Emergencia.id == id_emergencia,
        Emergencia.unidaddestino == unidad
    ).first()

    if not emergencia:
        return jsonify({
            "ok": False,
            "mensaje": "Emergencia no encontrada"
        }), 404

    cambios = False  # flag de control

    # ⏱️ Registrar atención SI NO existe (SIEMPRE)
    if emergencia.atencion is None:
        emergencia.atencion = db.func.now()
        cambios = True

    # 🔁 Cambiar estado SOLO si NO está cerrada
    if emergencia.estado != "Cerrado":
        emergencia.estado = "Atendido"
        cambios = True

    # 💾 Guardar solo si hubo cambios reales
    if cambios:
        db.session.commit()

    return jsonify({
        "ok": True,
        "mensaje": (
            "Atención registrada (emergencia cerrada)"
            if emergencia.estado == "Cerrado"
            else "Atención confirmada"
        ),
        "estado": emergencia.estado,
        "atencion": (
            emergencia.atencion.isoformat()
            if emergencia.atencion else None
        )
    }), 200



# =====================================================
# 📚 HISTORIAL DEL DÍA (CERRADAS)
# =====================================================
@recepcion_bp.route("/recepcion/emergencias/historial", methods=["GET"])
@jwt_required()
def historial_recepcion():
    unidad = obtener_unidad_recepcionista(get_jwt_identity())
    if not unidad:
        return jsonify([]), 200

    hoy = date.today()

    emergencias = (
        db.session.query(Emergencia, Embarazada, Persona)
        .join(Embarazada, Embarazada.curp == Emergencia.embarazada)
        .join(Persona, Persona.curp == Embarazada.curp)
        .filter(
            Emergencia.unidaddestino == unidad,
            Emergencia.estado == "Cerrado",
            db.func.date(Emergencia.cierre) == hoy
        )
        .order_by(Emergencia.cierre.desc())
        .all()
    )

    return jsonify([
        {
            "id": e.id,
            "nombre": f"{p.nombre} {p.app} {p.apm}",
            "riesgo": emb.riesgo,
            "fecha": e.cierre.isoformat()
        }
        for e, emb, p in emergencias
    ]), 200


# =====================================================
# 📄 DETALLE DE EMERGENCIA (TODOS LOS ESTADOS) ✅ FIX
# =====================================================
@recepcion_bp.route(
    "/recepcion/emergencias/<int:id_emergencia>",
    methods=["GET"]
)
@jwt_required()
def detalle_emergencia(id_emergencia):

    curp = get_jwt_identity()
    unidad = obtener_unidad_recepcionista(curp)

    if not unidad:
        return jsonify({"error": "Unidad no válida"}), 403

    # 🔑 Alias porque Persona se usa dos veces
    PersonaMedico = aliased(Persona)

    data = (
        db.session.query(
            Emergencia,
            Embarazada,
            Persona,
            Medico,
            UnidadMedica,
            PersonaMedico
        )
        .join(Embarazada, Embarazada.curp == Emergencia.embarazada)
        .join(Persona, Persona.curp == Embarazada.curp)
        .outerjoin(Medico, Medico.curp == Emergencia.medicoasignado)
        .outerjoin(PersonaMedico, PersonaMedico.curp == Medico.curp)
        .outerjoin(UnidadMedica, UnidadMedica.clave == Emergencia.unidaddestino)
        .filter(
            Emergencia.id == id_emergencia,
            Emergencia.unidaddestino == unidad
        )
        .first()
    )

    if not data:
        return jsonify({"error": "Emergencia no encontrada"}), 404

    e, emb, p, m, um, p_med = data

    # ======================
    # 🩺 SÍNTOMAS ASOCIADOS
    # ======================
    sintomas = (
        db.session.query(Sintoma, EmergenciaSintoma)
        .join(EmergenciaSintoma, EmergenciaSintoma.idsintoma == Sintoma.id)
        .filter(EmergenciaSintoma.idemergencia == e.id)
        .all()
    )

    return jsonify({

        # ======================
        # 🚑 EMERGENCIA
        # ======================
        "emergencia": {
            "id": e.id,
            "estado": e.estado,
            "niveltriage": e.niveltriage,
            "prioridad_interna": e.prioridad_interna,
            "fechas": {
                "inicio": e.aceptacion.isoformat() if e.aceptacion else None,
                "llegada": e.llegada.isoformat() if e.llegada else None,
                "atencion": e.atencion.isoformat() if e.atencion else None,
                "cierre": e.cierre.isoformat() if e.cierre else None
            }
        },

        # ======================
        # 🤰 PACIENTE
        # ======================
        "paciente": {
            "curp": emb.curp,
            "nombre": f"{p.nombre} {p.app} {p.apm}",
            "riesgo": emb.riesgo,
            "semanagestacion": emb.semanagestacion,
            "trimestre": emb.trimestre,
            "gposanguineo": emb.gposanguineo
        },

        # ======================
        # 👨‍⚕️ MÉDICO
        # ======================
        "medico": {
            "curp": m.curp if m else None,
            "cedula": m.cedula if m else None,
            "especialidad": m.especialidad if m else None,
            "nombre": (
                f"{p_med.nombre} {p_med.app} {p_med.apm}"
                if m and p_med else None
            )
        },

        # ======================
        # 🏥 UNIDAD DESTINO
        # ======================
        "unidad_destino": {
            "clave": um.clave if um else None,
            "nombre": um.nombre if um else None
        },

        # ======================
        # 🩺 SÍNTOMAS
        # ======================
        "sintomas": [
            {
                "id": s.id,
                "nombre": s.nombre,
                "descripcion": s.descripcion,
                "gravedad_base": s.gravedad_base,
                "hora_inicio": (
                    es.horainicio.isoformat()
                    if es.horainicio else None
                )
            }
            for s, es in sintomas
        ],

        # ======================
        # 📝 OBSERVACIONES
        # ======================
        "observaciones": {
            "razon_motor": e.razon_motor,
            "razon": e.razon,
            "observaciones_medico": e.observacionesmedico
        }

    }), 200
