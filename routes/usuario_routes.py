from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models.emergencia import Emergencia
from models.unidadmedica import UnidadMedica
from models.medico import Medico
from models.usuario import Usuario
from models.persona import Persona
from models.ambulancia import Ambulancia
from models.asignaunidad import AsignaUnidad
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from datetime import datetime

from models import db

usuario_bp = Blueprint("usuario_bp", __name__)

@usuario_bp.route("/auth/save_fcm", methods=["POST"])
@jwt_required()
def save_fcm():
    curp = get_jwt_identity()
    data = request.get_json() or {}

    token = data.get("token")
    if not token:
        return jsonify({"error": "Token FCM requerido"}), 400

    usuario = Usuario.query.filter_by(curp=curp).first()
    if not usuario:
        return jsonify({"error": "Usuario no encontrado"}), 404

    usuario.fcm_token = token
    db.session.commit()

    return jsonify({"message": "FCM guardado"}), 200
