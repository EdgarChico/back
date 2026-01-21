from flask import Blueprint, jsonify
from models.enfermedadcrocatalago import EnfermedadCroCatalogo

catalogo_bp = Blueprint("catalogo_bp", __name__)

@catalogo_bp.route("/catalogo/enfermedades", methods=["GET"])
def listar_enfermedades_cronicas():
    enfermedades = (
        EnfermedadCroCatalogo
        .query
        .order_by(EnfermedadCroCatalogo.nombre.asc())
        .all()
    )

    return jsonify([
        {
            "id": e.id,
            "nombre": e.nombre,
            "descripcion": e.descripcion,
            "gravedad_base": e.gravedad_base
        }
        for e in enfermedades
    ]), 200
