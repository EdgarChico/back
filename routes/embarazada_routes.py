from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models.emergencia import Emergencia
from models.unidadmedica import UnidadMedica
from models.medico import Medico
from models.persona import Persona
from models.ambulancia import Ambulancia
from models.asignaunidad import AsignaUnidad
from models.direccion import Direccion


embarazada_bp = Blueprint("embarazada_bp", __name__)

# ======================================================
# 🚨 EMERGENCIA ACTIVA DE LA EMBARAZADA
# ======================================================
@embarazada_bp.route("/embarazada/emergencia/activa", methods=["GET"])
@jwt_required()
def emergencia_activa_embarazada():
    curp = get_jwt_identity()
    claims = get_jwt()

    if claims.get("rol") != "embarazada":
        return jsonify({"error": "Acceso denegado"}), 403

    emergencia = Emergencia.query.filter(
        Emergencia.embarazada == curp,
        Emergencia.estado != "Cerrado"
    ).order_by(Emergencia.id.desc()).first()

    if not emergencia:
        return jsonify(None), 200

    return jsonify({
        "id": emergencia.id,
        "estado": emergencia.estado,
        "lat": float(emergencia.ubilatitud) if emergencia.ubilatitud else None,
        "lng": float(emergencia.ubilongitud) if emergencia.ubilongitud else None,
        "idambulancia": emergencia.idambulancia
    }), 200


# ======================================================
# 🚑 UBICACIÓN DE LA AMBULANCIA ASIGNADA
# ======================================================
@embarazada_bp.route("/embarazada/ambulancia/<int:id_emergencia>", methods=["GET"])
@jwt_required()
def ubicacion_ambulancia(id_emergencia):
    curp = get_jwt_identity()
    claims = get_jwt()

    if claims.get("rol") != "embarazada":
        return jsonify({"error": "Acceso denegado"}), 403

    emergencia = Emergencia.query.get(id_emergencia)
    if not emergencia:
        return jsonify({"error": "Emergencia no encontrada"}), 404

    if emergencia.embarazada != curp:
        return jsonify({"error": "No autorizada"}), 403

    if not emergencia.idambulancia:
        return jsonify({"error": "Ambulancia no asignada"}), 409

    amb = Ambulancia.query.filter_by(numero=emergencia.idambulancia).first()
    if not amb or amb.ubilatitud is None:
        return jsonify({"error": "Ambulancia sin ubicación"}), 409

    return jsonify({
        "lat": float(amb.ubilatitud),
        "lng": float(amb.ubilongitud),
        "ultima_actualizacion": amb.ultima_actualizacion.isoformat() if amb.ultima_actualizacion else None
    }), 200

@embarazada_bp.route("/embarazada/emergencia/detalle", methods=["GET"])
@jwt_required()
def detalle_emergencia_embarazada():
    curp = get_jwt_identity()
    claims = get_jwt()

    if claims.get("rol") != "embarazada":
        return jsonify({"error": "Acceso denegado"}), 403

    emergencia = (
        Emergencia.query
        .filter(
            Emergencia.embarazada == curp,
            Emergencia.estado != "Cerrado"
        )
        .order_by(Emergencia.id.desc())
        .first()
    )

    if not emergencia:
        return jsonify(None), 200

    # ======================
    # 🏥 UNIDAD MÉDICA
    # ======================
    unidad = (
        UnidadMedica.query
        .filter_by(clave=emergencia.unidaddestino)
        .first()
    )

    # ======================
    # 👩‍⚕️ MÉDICO
    # ======================
    medico = (
        Medico.query
        .filter_by(curp=emergencia.medicoasignado)
        .first()
    )

    medico_persona = (
        Persona.query
        .filter_by(curp=medico.curp)
        .first()
        if medico else None
    )

    # ======================
    # 🚑 AMBULANCIA
    # ======================
    ambulancia = (
        Ambulancia.query
        .filter_by(numero=emergencia.idambulancia)
        .first()
    )

    asignacion = (
        AsignaUnidad.query
        .filter_by(
            idambulancia=emergencia.idambulancia,
            activa=True
        )
        .first()
    )

    chofer = (
        Persona.query
        .filter_by(curp=asignacion.asignado)
        .first()
        if asignacion else None
    )

    # ======================
    # ⏱️ ETA (placeholder)
    # ======================
    tiempo_estimado = "Calculando..."  # luego ORS

    return jsonify({
        "emergencia": {
            "id": emergencia.id,
            "niveltriage": emergencia.niveltriage,   # ✅ AQUI
            "estado": emergencia.estado
        },
        "medico": {
            "hospital": unidad.nombre if unidad else None,
            "nombre": (
                f"{medico_persona.nombre} {medico_persona.app} {medico_persona.apm}"
                if medico_persona else None
            ),
        },
        "ambulancia": {
            "chofer": (
                f"{chofer.nombre} {chofer.app} {chofer.apm}"
                if chofer else None
            ),
            "numero": ambulancia.numero if ambulancia else None,
            "placa": ambulancia.placa if ambulancia else None,
            "cvunidad": ambulancia.cvunidad if ambulancia else None
        },
        "tiempo_estimado": tiempo_estimado
    }), 200

# ======================================================
# 📍 UBICACIÓN ACTUAL DE LA EMBARAZADA
# ======================================================
@embarazada_bp.route("/embarazada/emergencia/ubicacion", methods=["GET"])
@jwt_required()
def ubicacion_embarazada():
    curp = get_jwt_identity()

    emergencia = (
        Emergencia.query
        .filter(
            Emergencia.embarazada == curp,
            Emergencia.estado != "Cerrado"
        )
        .order_by(Emergencia.id.desc())
        .first()
    )

    if not emergencia:
        return jsonify({"error": "Sin emergencia activa"}), 404

    if emergencia.ubilatitud is None or emergencia.ubilongitud is None:
        return jsonify({"error": "Emergencia sin ubicación"}), 409

    return jsonify({
        "lat": float(emergencia.ubilatitud),
        "lng": float(emergencia.ubilongitud),
        "direccion": emergencia.directexto
    }), 200


# ======================================================
# 🏥 UBICACIÓN DEL HOSPITAL DESTINO
# ======================================================
@embarazada_bp.route("/embarazada/emergencia/hospital", methods=["GET"])
@jwt_required()
def ubicacion_hospital():
    curp = get_jwt_identity()

    emergencia = (
        Emergencia.query
        .filter(
            Emergencia.embarazada == curp,
            Emergencia.estado != "Cerrado"
        )
        .order_by(Emergencia.id.desc())
        .first()
    )

    if not emergencia or not emergencia.unidaddestino:
        return jsonify({"error": "Hospital no asignado"}), 404

    unidad = UnidadMedica.query.filter_by(
        clave=emergencia.unidaddestino
    ).first()

    if not unidad or not unidad.iddireccion:
        return jsonify({"error": "Hospital sin dirección"}), 404

    direccion = Direccion.query.get(unidad.iddireccion)

    if not direccion or not direccion.coorlatitud or not direccion.coorlongitud:
        return jsonify({"error": "Hospital sin coordenadas"}), 409

    return jsonify({
        "lat": float(direccion.coorlatitud),
        "lng": float(direccion.coorlongitud),
        "nombre": unidad.nombre,
        "direccion": f"{direccion.calle} {direccion.numext or ''}, {direccion.referencia or ''}"
    }), 200

  