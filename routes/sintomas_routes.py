from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from models.sintoma import Sintoma

# 🔥 PREFIJO CLARO
sintomas_bp = Blueprint("sintomas_bp", __name__, url_prefix="/sintomas")


@sintomas_bp.route("", methods=["GET"])
@jwt_required()
def obtener_sintomas():
    sintomas = Sintoma.query.all()

    return jsonify([
        {
            "id": s.id,
            "nombre": s.nombre,
            "descripcion": s.descripcion,
            "gravedad": s.gravedad_base
        }
        for s in sintomas
    ]), 200
