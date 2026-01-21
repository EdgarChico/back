from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from datetime import datetime
from models import db
from models.notificacion import Notificacion
from models.ambulancia import Ambulancia
from models.unidadmedica import UnidadMedica

notificacion_bp = Blueprint('notificacion_bp', __name__)

# ===============================================================
# Crear una nueva notificación
# ===============================================================
@notificacion_bp.route("/notificacion", methods=["POST"])
@jwt_required()
def registrar_notificacion():
    data = request.get_json()

    try:
        destinatario_tipo = data.get("destinatariotipo", "Paciente")
        unidad_destino = data.get("unidaddestinatario")

        # =======================================================
        # Validar ambulancias
        # =======================================================
        if destinatario_tipo.lower() == "ambulancia":
            ambulancias = Ambulancia.query.all()
            if not ambulancias:
                return jsonify({
                    "message": "No hay ambulancias registradas en el sistema"
                }), 404

            if unidad_destino and not any(a.cvunidad == unidad_destino for a in ambulancias):
                return jsonify({
                    "message": f"La ambulancia '{unidad_destino}' no existe o no está registrada"
                }), 404

        # =======================================================
        # Validar unidades médicas
        # =======================================================
        elif destinatario_tipo.lower() in ["unidad", "unidad_medica", "unidad médica"]:
            unidades = UnidadMedica.query.filter(UnidadMedica.etdoperativo == "Activo").all()

            if not unidades:
                return jsonify({
                    "message": "No hay unidades médicas activas registradas en el sistema"
                }), 404

            if unidad_destino and not any(u.clave == unidad_destino for u in unidades):
                return jsonify({
                    "message": f"La unidad médica '{unidad_destino}' no existe o no está registrada"
                }), 404

        # =======================================================
        # Crear la notificación
        # =======================================================
        noti = Notificacion(
            idemergencia=data.get("idemergencia"),
            destinatario=data.get("destinatario"),
            destinatariotipo=destinatario_tipo,
            unidaddestinatario=unidad_destino,
            tipomensaje=data.get("tipomensaje", "Alerta inicial"),
            mensaje=data.get("mensaje"),
            envio=datetime.utcnow(),
            estado="Enviada",
            metodo="Sistema",
            intentos_envio=1,
            prioridad=3
        )

        db.session.add(noti)
        db.session.commit()

        return jsonify({"message": "Notificación registrada correctamente"}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


# ===============================================================
# Obtener todas las notificaciones
# ===============================================================
@notificacion_bp.route("/notificaciones", methods=["GET"])
@jwt_required()
def listar_notificaciones():
    notis = Notificacion.query.all()

    if not notis:
        return jsonify({"message": "No hay notificaciones registradas"}), 404

    resultado = [
        {
            "id": n.id,
            "idemergencia": n.idemergencia,
            "destinatario": n.destinatario,
            "tipo": n.destinatariotipo,
            "mensaje": n.mensaje,
            "envio": n.envio.strftime("%Y-%m-%d %H:%M:%S"),
            "estado": n.estado,
            "metodo": n.metodo
        }
        for n in notis
    ]
    return jsonify(resultado), 200

@notificacion_bp.route("/notificaciones/ambulancia/<cvunidad>", methods=["GET"])
@jwt_required()
def notificaciones_ambulancia(cvunidad):
    notis = Notificacion.query.filter_by(destinatario=cvunidad, destinatariotipo="Ambulancia").all()

    resultado = [
        {
            "id": n.id,
            "idemergencia": n.idemergencia,
            "mensaje": n.mensaje,
            "tiempo": n.envio.strftime("%Y-%m-%d %H:%M"),
            "estado": n.estado,
        }
        for n in notis
    ]

    return jsonify(resultado), 200

