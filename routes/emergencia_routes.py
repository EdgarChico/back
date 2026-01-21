from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models import db
from models.colatriaje import ColaTriage
from motor.hibrido.evaluador_hibrido import evaluar_triaje
from utils.geocoding import obtener_direccion_desde_gps

emergencia_bp = Blueprint("emergencia_bp", __name__)

@emergencia_bp.route("/emergencia", methods=["POST"])
@jwt_required()
def registrar_emergencia():

    data = request.get_json()
    curp = get_jwt_identity()
    claims = get_jwt()
    rol = claims.get("rol", "embarazada")

    sintomas = data.get("sintomas", [])
    clinicos = data.get("clinicos", {})
    enfermedades = data.get("enfermedades", {})

    lat = data.get("lat")
    lng = data.get("lng")

    # ===============================
    # OBTENER DIRECCIÓN
    # ===============================
    direccion_texto = None
    if lat is not None and lng is not None:
        direccion_texto = obtener_direccion_desde_gps(lat, lng)

    # ===============================
    # EVALUAR TRIAGE
    # ===============================
    resultado = evaluar_triaje({
        "curp": curp,
        "sintomas": sintomas,
        "clinicos": clinicos,
        "enfermedades": enfermedades
    })

    # ===============================
    # GUARDAR EN COLA (SIEMPRE)
    # ===============================
    cola = ColaTriage(
        curp=curp,
        triaje=resultado["triaje"],
        prioridad_externa=resultado["prioridad"],
        prioridad_interna=resultado["prioridad_interna"],
        razon=resultado.get("razon"),

        sintomas=sintomas,
        enfermedades=enfermedades,
        clinicos=clinicos,

        latitud=str(lat) if lat else None,
        longitud=str(lng) if lng else None,
        directexto=direccion_texto
    )

    db.session.add(cola)
    db.session.commit()

    # ===============================
    # NOTIFICACIONES (OPCIONAL)
    # ===============================
    if rol == "ambulancia":
        # aquí iría la lógica real de notificación
        print("🔔 Notificación enviada a ambulancia")
    else:
        # ⚠️ SOLO LOG, NO ERROR
        print("ℹ️ No se registran notificaciones (no es ambulancia)")

    # ===============================
    # RESPUESTA AL MÓVIL (SIEMPRE OK)
    # ===============================
    return jsonify({
        "message": "Emergencia registrada correctamente",
        "triaje": resultado["triaje"],
        "prioridad": resultado["prioridad"],
        "razon": resultado.get("razon")
    }), 201


