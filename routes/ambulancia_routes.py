from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from datetime import datetime

from models import db
from models.emergencia import Emergencia
from models.ambulancia import Ambulancia
from models.asignaunidad import AsignaUnidad

ambulancia_bp = Blueprint("ambulancia_bp", __name__)

# ======================================================
# 🚑 PERFIL DE LA AMBULANCIA
# ======================================================
@ambulancia_bp.route("/ambulancia/perfil", methods=["GET"])
@jwt_required()
def perfil_ambulancia():
    curp = get_jwt_identity()
    claims = get_jwt()

    if claims.get("rol") != "ambulancia":
        return jsonify({"error": "Acceso denegado"}), 403

    asignacion = AsignaUnidad.query.filter_by(
        asignado=curp,
        activa=True
    ).first()

    if not asignacion:
        return jsonify({"error": "Sin ambulancia asignada"}), 404

    amb = Ambulancia.query.filter_by(numero=asignacion.idambulancia).first()
    if not amb:
        return jsonify({"error": "Ambulancia no encontrada"}), 404

    return jsonify({
        "numero": amb.numero,
        "placa": amb.placa,
        "estado": amb.estado,
        "lat": float(amb.ubilatitud) if amb.ubilatitud else None,
        "lng": float(amb.ubilongitud) if amb.ubilongitud else None,
        "direccion": amb.direcciontexto,
        "ultima_actualizacion": amb.ultima_actualizacion.isoformat()
        if amb.ultima_actualizacion else None
    }), 200


# ======================================================
# 📋 EMERGENCIAS ACTIVAS ASIGNADAS A LA AMBULANCIA
# ======================================================
@ambulancia_bp.route("/ambulancia/emergencias/activas", methods=["GET"])
@jwt_required()
def listado_emergencias_activas():
    curp = get_jwt_identity()
    claims = get_jwt()

    if claims.get("rol") != "ambulancia":
        return jsonify({"error": "Acceso denegado"}), 403

    asignacion = AsignaUnidad.query.filter_by(
        asignado=curp,
        activa=True
    ).first()

    if not asignacion:
        return jsonify([]), 200

    emergencias = Emergencia.query.filter(
        Emergencia.idambulancia == asignacion.idambulancia,
        Emergencia.estado != "Cerrado"
    ).order_by(Emergencia.id.desc()).all()

    return jsonify([
        {
            "id": e.id,
            "niveltriage": e.niveltriage,
            "estado": e.estado,
            "fecha": e.fechaini.isoformat() if e.fechaini else None,
            "hora": str(e.horaini) if e.horaini else None
        }
        for e in emergencias
    ]), 200


# ======================================================
# 📍 UBICACIÓN DEL PACIENTE (LAT/LNG DE EMERGENCIA)
# ======================================================
@ambulancia_bp.route("/ambulancia/ubicacion/<int:id_emergencia>", methods=["GET"])
@jwt_required()
def ubicacion_paciente(id_emergencia):
    emergencia = Emergencia.query.get(id_emergencia)

    if not emergencia:
        return jsonify({"error": "Emergencia no encontrada"}), 404

    if emergencia.ubilatitud is None or emergencia.ubilongitud is None:
        return jsonify({"error": "Emergencia sin ubicación"}), 409

    return jsonify({
        "lat": float(emergencia.ubilatitud),
        "lng": float(emergencia.ubilongitud)
    }), 200


# ======================================================
# 🚑 INICIAR TRASLADO (EN CAMINO AL PACIENTE)
# ======================================================
@ambulancia_bp.route("/ambulancia/emergencia/<int:id_emergencia>/traslado", methods=["POST"])
@jwt_required()
def iniciar_traslado(id_emergencia):
    curp = get_jwt_identity()
    claims = get_jwt()

    if claims.get("rol") != "ambulancia":
        return jsonify({"error": "Acceso denegado"}), 403

    asignacion = AsignaUnidad.query.filter_by(
        asignado=curp,
        activa=True
    ).first()

    if not asignacion:
        return jsonify({"error": "Ambulancia no asignada"}), 404

    emergencia = Emergencia.query.filter_by(
        id=id_emergencia,
        idambulancia=asignacion.idambulancia
    ).first()

    if not emergencia:
        return jsonify({"error": "Emergencia no encontrada"}), 404

    emergencia.estado = "En traslado"
    db.session.commit()

    return jsonify({
        "ok": True,
        "mensaje": "Traslado iniciado"
    }), 200


# ======================================================
# 📍 ACTUALIZAR UBICACIÓN DE LA AMBULANCIA (CADA 60s)
# ======================================================
@ambulancia_bp.route("/ambulancia/ubicacion", methods=["POST"])
@jwt_required()
def actualizar_ubicacion_ambulancia():
    curp = get_jwt_identity()
    claims = get_jwt()

    if claims.get("rol") != "ambulancia":
        return jsonify({"error": "Acceso denegado"}), 403

    data = request.get_json() or {}
    lat = data.get("lat")
    lng = data.get("lng")
    direccion = data.get("direccion")

    if lat is None or lng is None:
        return jsonify({"error": "Latitud y longitud requeridas"}), 400

    asignacion = AsignaUnidad.query.filter_by(
        asignado=curp,
        activa=True
    ).first()

    if not asignacion:
        return jsonify({"error": "Ambulancia no asignada"}), 404

    ambulancia = Ambulancia.query.filter_by(
        numero=asignacion.idambulancia
    ).first()

    if not ambulancia:
        return jsonify({"error": "Ambulancia no encontrada"}), 404

    ambulancia.ubilatitud = lat
    ambulancia.ubilongitud = lng
    ambulancia.direcciontexto = direccion
    ambulancia.ultima_actualizacion = db.func.now()

    db.session.commit()

    return jsonify({"ok": True}), 200


# ======================================================
# 🏥 LLEGADA AL HOSPITAL
# ======================================================
@ambulancia_bp.route("/ambulancia/emergencia/<int:id_emergencia>/llegada", methods=["POST"])
@jwt_required()
def llegada_hospital(id_emergencia):
    curp = get_jwt_identity()
    claims = get_jwt()

    if claims.get("rol") != "ambulancia":
        return jsonify({"error": "Acceso denegado"}), 403

    asignacion = AsignaUnidad.query.filter_by(
        asignado=curp,
        activa=True
    ).first()

    if not asignacion:
        return jsonify({"error": "Ambulancia no asignada"}), 404

    emergencia = Emergencia.query.filter_by(
        id=id_emergencia,
        idambulancia=asignacion.idambulancia
    ).first()

    if not emergencia:
        return jsonify({"error": "Emergencia no encontrada"}), 404

    emergencia.llegada = db.func.now()

    ambulancia = Ambulancia.query.filter_by(
        numero=asignacion.idambulancia
    ).first()

    if ambulancia:
        ambulancia.estado = "Disponible"
        ambulancia.ultima_actualizacion = db.func.now()

    db.session.commit()

    return jsonify({
        "ok": True,
        "mensaje": "Llegada registrada y ambulancia liberada"
    }), 200
