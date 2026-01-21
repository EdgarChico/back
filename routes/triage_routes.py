from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from models import db
from models.colatriaje import ColaTriage
from models.persona import Persona
from models.direccion import Direccion
from utils.geocoding import obtener_direccion_desde_gps
from models.emergencia import Emergencia
from motor.hibrido.evaluador_hibrido import evaluar_triaje

triage_bp = Blueprint("triage", __name__, url_prefix="/triage")

# =====================================================
# 🔍 SOLO CALCULAR TRIAGE (NO GUARDA NADA)
# =====================================================
@triage_bp.route("/calcular", methods=["POST"])
@jwt_required()
def calcular_triaje():
    data = request.get_json() or {}

    # 🔑 CURP DESDE TOKEN
    curp = get_jwt_identity()
    data["curp"] = curp

    # =============================
    # 1️⃣ EVALUAR TRIAGE
    # =============================
    resultado = evaluar_triaje(data)

    return jsonify(resultado), 200

@triage_bp.route("/confirmar", methods=["POST"])
@jwt_required()
def confirmar_triaje():
    data = request.get_json() or {}
    curp = get_jwt_identity()

    sintomas = data.get("sintomas", [])
    clinicos = data.get("clinicos", {})
    enfermedades = data.get("enfermedades", {})

    latitud = data.get("latitud")
    longitud = data.get("longitud")

    if not sintomas:
        return jsonify({"error": "Síntomas requeridos"}), 400

    # =============================
    # 1️⃣ FALLBACK SI NO HAY GPS
    # =============================
    if not latitud or not longitud:
        persona = Persona.query.filter_by(curp=curp).first()
        if not persona or not persona.iddireccion:
            return jsonify({
                "error": "No se pudo obtener ubicación ni dirección registrada"
            }), 400

        direccion = Direccion.query.get(persona.iddireccion)
        if not direccion or not direccion.coorlatitud or not direccion.coorlongitud:
            return jsonify({
                "error": "Dirección registrada sin coordenadas"
            }), 400

        latitud = float(direccion.coorlatitud)
        longitud = float(direccion.coorlongitud)

    # =============================
    # 2️⃣ TEXTO DE DIRECCIÓN
    # =============================
    directexto = obtener_direccion_desde_gps(latitud, longitud)

    if not directexto:
        directexto = "Ubicación proporcionada por la paciente"

    # =============================
    # 3️⃣ RE-EVALUAR TRIAGE
    # =============================
    data_eval = {
        "curp": curp,
        "sintomas": sintomas,
        "clinicos": clinicos,
        "enfermedades": enfermedades,
    }

    resultado = evaluar_triaje(data_eval)

    # =============================
    # 4️⃣ GUARDAR COLA TRIAGE
    # =============================
    cola = ColaTriage(
        curp=curp,
        triaje=resultado["triaje"],
        prioridad_externa=resultado["prioridad"],
        prioridad_interna=resultado["prioridad_interna"],
        razon=resultado["razon"],
        sintomas=sintomas,
        clinicos=clinicos,
        enfermedades=enfermedades,
        latitud=latitud,
        longitud=longitud,
        directexto=directexto,
    )

    db.session.add(cola)
    db.session.commit()

    return jsonify({"ok": True}), 201