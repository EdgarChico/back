from flask import Blueprint, request, jsonify
from models import db
from models.colonia import Colonia

# este blueprint agrupa todas las rutas relacionadas con informacion geografica como colonias y codigos postales
geo_bp = Blueprint("geo_bp", __name__)

# obtener colonias usando un codigo postal enviado por la usuaria
@geo_bp.route("/colonias", methods=["GET"])
def obtener_colonias_por_cp():
    # se obtiene el codigo postal desde los parametros de la url
    cp = request.args.get("cp")

    # se valida que se haya enviado el codigo postal
    if not cp:
        return jsonify({"error": "Debe proporcionar un código postal (cp)"}), 400

    # se consultan todas las colonias registradas con ese codigo postal
    colonias = Colonia.query.filter_by(codigo_postal=cp).all()

    # si no hay coincidencias se devuelve un mensaje indicandolo
    if not colonias:
        return jsonify({"message": "No se encontraron colonias para ese código postal"}), 404

    # se construye una lista con los datos necesarios de cada colonia
    resultado = []
    for c in colonias:
        # se limpia la ciudad para manejar valores nulos o espacios innecesarios
        ciudad = (c.ciudad or "").strip()
        resultado.append({
            "id": c.id,
            "nombre": c.nombre,
            "asentamiento": c.asentamiento,
            "ciudad": ciudad if ciudad else None,
            "codigo_postal": c.codigo_postal
        })

    # se devuelve la lista completa de colonias encontradas
    return jsonify(resultado), 200


# obtener el codigo postal y detalles completos de una colonia usando su id
@geo_bp.route("/codigo_postal", methods=["GET"])
def obtener_cp_por_colonia():
    # se obtiene el idcolonia desde los parametros de la url
    idcolonia = request.args.get("idcolonia")

    # se valida que se haya enviado el identificador de colonia
    if not idcolonia:
        return jsonify({"error": "Debe proporcionar un idcolonia"}), 400

    # se consulta la colonia usando su id
    colonia = Colonia.query.filter_by(id=idcolonia).first()

    # si no existe una colonia con ese id se devuelve mensaje
    if not colonia:
        return jsonify({"message": "No se encontró una colonia con ese ID"}), 404

    # se arma la respuesta con los datos completos de la colonia
    resultado = {
        "id": colonia.id,
        "nombre": colonia.nombre,
        "codigo_postal": colonia.codigo_postal,
        "asentamiento": colonia.asentamiento,
        "ciudad": colonia.ciudad,
        "idmunicipio": colonia.idmunicipio
    }

    # se devuelve la informacion encontrada
    return jsonify(resultado), 200
