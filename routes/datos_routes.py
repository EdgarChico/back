# =====================================================
# IMPORTS
# =====================================================

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt

from models import db
from models.persona import Persona
from models.direccion import Direccion
from models.embarazada import Embarazada
from models.colonia import Colonia
from models.enfermedadcronica import EnfermedadCronica


# =====================================================
# BLUEPRINT
# =====================================================

datos_bp = Blueprint("datos_bp", __name__, url_prefix="/datos")


# =====================================================
# OBTENER DATOS GENERALES
# =====================================================
@datos_bp.route("", methods=["GET"])
@jwt_required()
def obtener_datos():

    curp = get_jwt_identity()
    claims = get_jwt()
    rol = claims.get("rol")

    persona = Persona.query.filter_by(curp=curp).first()
    if not persona:
        return jsonify({"message": "Persona no encontrada"}), 404

    embarazada = Embarazada.query.filter_by(curp=curp).first()

    # 🔥 USAR RELACIÓN ORM
    direccion = Direccion.query.get(persona.iddireccion)
    colonia = direccion.colonia if direccion else None

    # =========================
    # ENFERMEDADES CRÓNICAS
    # =========================
    enfermedades = []
    if embarazada:
        registros = EnfermedadCronica.query.filter_by(embarazada=curp).all()
        enfermedades = [
            {
                "idcatalogo": r.idcatalogo,
                "nombre": r.catalogo.nombre,
                "controlada": r.controlada
            }
            for r in registros
        ]

    return jsonify({
        "curp": persona.curp,
        "nombre": persona.nombre,
        "app": persona.app,
        "apm": persona.apm,
        "telefono": persona.telefono,
        "correo": persona.correo,
        "sexo": persona.sexo,
        "rol": rol,
        "fecnacimiento": str(persona.fecnacimiento) if persona.fecnacimiento else None,
        "fecregistro": str(persona.fecregistro) if persona.fecregistro else None,

        # =========================
        # DIRECCIÓN
        # =========================
        "direccion": {
            "calle": direccion.calle if direccion else None,
            "numext": direccion.numext if direccion else None,
            "numint": direccion.numint if direccion else None,
            "referencia": direccion.referencia if direccion else None,

            # 🔥 MOSTRAR
            "colonia": colonia.nombre if colonia else None,
            "codigo_postal": colonia.codigo_postal if colonia else None,
            "ciudad": colonia.ciudad if colonia else None,

            # 🔑 CLAVE PARA EDITAR
            "idcolonia": colonia.id if colonia else None
        },

        # =========================
        # EMBARAZO
        # =========================
        "embarazo": {
            "semanas": embarazada.semanagestacion if embarazada else None,
            "trimestre": embarazada.trimestre if embarazada else None,
            "riesgo": embarazada.riesgo if embarazada else None,
            "gposanguineo": embarazada.gposanguineo if embarazada else None,
            "contactoemer": embarazada.contactoemer if embarazada else None
        },

        "enfermedades": enfermedades
    }), 200


# =====================================================
# ACTUALIZAR DATOS GENERALES
# =====================================================
@datos_bp.route("", methods=["PUT"])
@jwt_required()
def actualizar_datos():

    curp = get_jwt_identity()
    data = request.get_json() or {}

    persona = Persona.query.filter_by(curp=curp).first()
    if not persona:
        return jsonify({"message": "Persona no encontrada"}), 404

    # =========================
    # DATOS PERSONALES
    # =========================
    if "telefono" in data:
        persona.telefono = data["telefono"]

    if "correo" in data:
        persona.correo = data["correo"]

    # =========================
    # DIRECCIÓN
    # =========================
    if "direccion" in data:
        dir_data = data["direccion"]
        direccion = Direccion.query.get(persona.iddireccion)

        if not direccion:
            return jsonify({"message": "Dirección no encontrada"}), 404

        for campo in ["calle", "numext", "numint", "referencia"]:
            if campo in dir_data:
                setattr(direccion, campo, dir_data[campo])

        # 🔥 VALIDAR BIEN idcolonia
        if "idcolonia" in dir_data and dir_data["idcolonia"]:
            colonia = Colonia.query.get(dir_data["idcolonia"])
            if not colonia:
                return jsonify({"message": "Colonia inválida"}), 400
            direccion.idcolonia = colonia.id

    # =========================
    # EMBARAZO
    # =========================
    if "embarazo" in data:
        emb_data = data["embarazo"]
        embarazada = Embarazada.query.filter_by(curp=curp).first()

        if embarazada and "contactoemer" in emb_data:
            embarazada.contactoemer = emb_data["contactoemer"]

    try:
        db.session.commit()
        return jsonify({"message": "Datos actualizados correctamente"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
