from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt
from jwt_blacklist import jwt_blacklist

# este blueprint agrupa las rutas relacionadas con el cierre de sesión de los usuarios
logout_bp = Blueprint('logout_bp', __name__)

@logout_bp.route("/auth/logout", methods=["POST"])
@jwt_required()
def logout():
    jti = get_jwt()["jti"]
    jwt_blacklist.add(jti)

    return jsonify({
        "message": "sesión cerrada e invalidada"
    }), 200
