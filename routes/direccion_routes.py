from flask import Blueprint, jsonify
from models import db
from sqlalchemy import text
from flask_jwt_extended import jwt_required


direccion_bp = Blueprint('direccion_bp', __name__)

@direccion_bp.route("/direccion/<cp>", methods=["GET"])
#@jwt_required()
def obtener_direccion(cp):
    """Devuelve colonias, municipio y estado según el código postal."""
    try:
        
        cp = int(cp)
        query_sql = text("""
            SELECT 
                c.id AS idcolonia,
                c.nombre AS colonia,
                m.nombre AS municipio,
                e.nombre AS estado
            FROM colonias c
            JOIN municipios m ON c.idmunicipio = m.id
            JOIN estados e ON m.idestado = e.id
            WHERE c.codigo_postal = :cp
        """)
        result = db.session.execute(query_sql, {"cp": cp}).fetchall()
        if not result:
            return jsonify({"message": "No se encontraron resultados"}), 404
        estado = result[0].estado
        municipio = result[0].municipio
        colonias = []

        for r in result:
            colonias.append({
                "id": r.idcolonia,
                "nombre": r.colonia,
                "codigo_postal": cp,
                "ciudad": getattr(r, "ciudad", None)  # si aplica
        })

        #colonias = [{"id": r.idcolonia, "nombre": r.colonia} for r in result]

        #colonias = [r.colonia for r in result]

        return jsonify({
            "estado": estado,
            "municipio": municipio,
            "colonias": colonias
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
