from flask import Blueprint, request, jsonify
from models.colonia import Colonia

colonias_bp = Blueprint("colonias_bp", __name__)

@colonias_bp.route("/colonias", methods=["GET"])
def obtener_colonias_por_cp():
    cp = request.args.get("cp")

    if not cp:
        return jsonify({"error": "Código postal requerido"}), 400

    colonias = (
        Colonia.query
        .filter(Colonia.codigo_postal == cp)
        .order_by(Colonia.nombre.asc())
        .all()
    )

    if not colonias:
        return jsonify({
            "codigo_postal": cp,
            "estado": None,
            "municipio": None,
            "ciudad": None,
            "colonias": []
        }), 200

    colonia_ref = colonias[0]
    municipio = colonia_ref.municipio
    estado = municipio.estado  # ✅ ahora sí existe

    return jsonify({
        "codigo_postal": cp,
        "estado": estado.nombre,
        "municipio": municipio.nombre,
        "ciudad": colonia_ref.ciudad,
        "colonias": [
            {
                "id": c.id,
                "nombre": c.nombre
            }
            for c in colonias
        ]
    }), 200
