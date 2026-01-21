# =====================================================
# IMPORTS
# =====================================================
# ===== socket =====
from services.socket_service import socketio

# ===== standard library =====
import os
import time
import random
import smtplib
import requests
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ===== third-party =====
from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity
)

from werkzeug.security import generate_password_hash, check_password_hash

# ===== local =====
from models import db
from models.persona import Persona
from models.usuario import Usuario
from models.embarazada import Embarazada
from models.direccion import Direccion
from models.enfermedadcrocatalago import EnfermedadCroCatalogo
from models.enfermedadcronica import EnfermedadCronica
from models.colonia import Colonia



# =====================================================
# BLUEPRINT
# =====================================================

auth_bp = Blueprint("auth_bp", __name__)


# =====================================================
# REGISTRO DE EMBARAZADA
# =====================================================
@auth_bp.route("/auth/register", methods=["POST"])
def registrar_embarazada():
    data = request.get_json() or {}

    correo = data.get("correo")
    contrasena = data.get("contrasena")
    curp = data.get("curp")

    # =========================
    # VALIDACIONES BÁSICAS
    # =========================
    if not correo or not contrasena or not curp:
        return jsonify({"message": "Datos incompletos"}), 400

    if Persona.query.filter_by(correo=correo).first():
        return jsonify({"message": "El correo ya está registrado"}), 400

    if Persona.query.filter_by(curp=curp).first():
        return jsonify({"message": "La CURP ya está registrada"}), 400

    try:
        # =========================
        # DIRECCIÓN (OPCIONAL)
        # =========================
        direccion = None
        if data.get("direccion"):
            d = data["direccion"]

            idcolonia = d.get("idcolonia")

            # 🔐 VALIDACIÓN CLAVE (NO EXISTÍA ANTES)
            if idcolonia:
                colonia = Colonia.query.get(idcolonia)
                if not colonia:
                    return jsonify({"message": "Colonia inválida"}), 400

            direccion = Direccion(
                idcolonia=idcolonia,
                calle=d.get("calle"),
                numint=d.get("numint", "S/N"),
                numext=d.get("numext", ""),
                referencia=d.get("referencia"),
                coorlatitud=d.get("coorlatitud"),
                coorlongitud=d.get("coorlongitud")
            )

            db.session.add(direccion)
            db.session.flush()  # obtiene direccion.id

        # =========================
        # PERSONA
        # =========================
        persona = Persona(
            curp=curp,
            nombre=data.get("nombre"),
            app=data.get("app"),
            apm=data.get("apm"),
            sexo=1,  # femenino
            telefono=data.get("telefono"),
            correo=correo,
            idrol=7,  # EMBARAZADA
            iddireccion=direccion.id if direccion else None,
            fecnacimiento=data.get("fecnacimiento"),
            fecregistro=datetime.utcnow().date()
        )
        db.session.add(persona)
        db.session.flush()

        # =========================
        # USUARIO
        # =========================
        usuario = Usuario(
            curp=curp,
            username=curp,
            contrasena=generate_password_hash(contrasena),
            etdusuario="Validado",
            fecvalidacion=datetime.utcnow()
        )
        db.session.add(usuario)

        # =========================
        # EMBARAZADA
        # =========================
        embarazada = Embarazada(
            curp=curp,
            semanagestacion=data.get("semanagestacion"),
            trimestre=data.get("trimestre"),
            riesgo=data.get("riesgo", "Bajo"),
            numeroembarazo=data.get("numeroembarazo", 1),
            estadogestacion="Gestante",
            gposanguineo=data.get("gposanguineo"),
            contactoemer=data.get("contactoemer"),
            ultimaconsulta=datetime.utcnow().date()
        )
        db.session.add(embarazada)

        # =========================
        # ENFERMEDADES CRÓNICAS (OPCIONAL)
        # =========================
        for enf in data.get("enfermedades", []):
            db.session.add(
                EnfermedadCronica(
                    embarazada=curp,
                    idcatalogo=enf.get("idcatalogo"),
                    controlada=enf.get("controlada", "No")
                )
            )

        # =========================
        # COMMIT FINAL
        # =========================
        db.session.commit()
        return jsonify({"message": "Registro exitoso"}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


# =====================================================
# LOGIN GENERAL (CORREO O USERNAME)
# =====================================================

@auth_bp.route("/auth/login", methods=["POST"])
def login():
    data = request.get_json() or {}

    identificador = data.get("correo")
    contrasena = data.get("contrasena")

    if not identificador or not contrasena:
        return jsonify({"message": "Datos incompletos"}), 400

    usuario = (
        db.session.query(Usuario)
        .join(Persona, Persona.curp == Usuario.curp)
        .filter(
            (Persona.correo == identificador) |
            (Usuario.username == identificador)
        )
        .first()
    )

    if not usuario:
        return jsonify({"message": "Usuario no encontrado"}), 404

    if not usuario.contrasena:
        return jsonify({"message": "Usuario sin contraseña"}), 409

    if not check_password_hash(usuario.contrasena, contrasena):
        return jsonify({"message": "Contraseña incorrecta"}), 401

    # 🔒 BLOQUEO POR VALIDACIÓN
    if usuario.etdusuario != "Validado":
        return jsonify({"message": "El usuario no ha sido validado"}), 403

    persona = Persona.query.filter_by(curp=usuario.curp).first()
    if not persona:
        return jsonify({"message": "Persona no encontrada"}), 404

    roles_map = {
        1: "administrador",
        2: "rh",
        3: "medico",
        4: "enfermeria",
        5: "recepcionista",
        6: "ambulancia",
        7: "embarazada",
    }

    rol = roles_map.get(persona.idrol, "desconocido")

    token = create_access_token(
        identity=persona.curp,
        additional_claims={"rol": rol},
    )

    return jsonify({
        "token": token,
        "rol": rol,
        "curp": persona.curp,
        "nombre": persona.nombre,
        "correo": persona.correo
    }), 200


# =====================================================
# BREVO EMAIL
# =====================================================

def enviar_correo_smtp(destino, asunto, html):
    try:
        api_key = os.getenv("BREVO_API_KEY")
        sender_email = os.getenv("BREVO_SENDER_EMAIL")
        sender_name = os.getenv("BREVO_SENDER_NAME", "SITEO-D")

        if not api_key or not sender_email:
            raise ValueError("Configuración de Brevo incompleta")

        url = "https://api.brevo.com/v3/smtp/email"

        headers = {
            "accept": "application/json",
            "api-key": api_key,
            "content-type": "application/json"
        }

        payload = {
            "sender": {
                "email": sender_email,
                "name": sender_name
            },
            "to": [
                {"email": destino}
            ],
            "subject": asunto,
            "htmlContent": html
        }

        response = requests.post(url, json=payload, headers=headers, timeout=10)

        if response.status_code not in (200, 201):
            print("Error Brevo:", response.status_code, response.text)
            return False

        return True

    except Exception as e:
        print("Error enviando correo con Brevo:", e)
        return False



# =====================================================
# CÓDIGOS DE VERIFICACIÓN
# =====================================================

codes_cache = {}

@auth_bp.route("/auth/send_code", methods=["POST"])
def send_code():
    data = request.get_json() or {}
    correo = data.get("correo")

    if not correo:
        return jsonify({"error": "Correo requerido"}), 400

    code = str(random.randint(100000, 999999))
    exp_time = time.time() + 60  # 1 minuto

    codes_cache[correo] = {
        "code": code,
        "exp": exp_time
    }

    html = f"""
        <div style="font-family: Arial, sans-serif;">
            <h2 style="color:#991547;">Verificación de correo SITEO-D</h2>
            <p>Tu código de verificación es:</p>
            <h1 style="letter-spacing:4px;">{code}</h1>
            <p style="font-size:12px;color:#555;">
                Válido por 1 minuto. No compartas este código.
            </p>
        </div>
    """

    enviado = enviar_correo_smtp(
        destino=correo,
        asunto="Código de verificación SITEO-D",
        html=html
    )

    if enviado:
        return jsonify({"message": "Código enviado correctamente"}), 200

    return jsonify({"error": "No se pudo enviar el correo"}), 500



@auth_bp.route("/auth/verify", methods=["POST"])
def verify_code():
    data = request.get_json() or {}
    correo = data.get("correo")
    code = data.get("codigo")

    if not correo or not code:
        return jsonify({"error": "Correo y código requeridos"}), 400

    entry = codes_cache.get(correo)

    if not entry:
        return jsonify({"error": "No se ha enviado un código"}), 400

    if time.time() > entry["exp"]:
        del codes_cache[correo]
        return jsonify({"error": "Código expirado"}), 400

    if entry["code"] != code:
        return jsonify({"error": "Código incorrecto"}), 400

    del codes_cache[correo]
    return jsonify({"message": "Verificación exitosa"}), 200

# =====================================================
# GUARDAR TOKEN FCM
# =====================================================

@auth_bp.route("/auth/save_token", methods=["POST"])
@jwt_required()
def save_fcm_token():
    try:
        # CURP desde el JWT
        current_user = get_jwt_identity()

        data = request.get_json() or {}
        fcm_token = data.get("token")

        if not fcm_token:
            return jsonify({"error": "Token FCM requerido"}), 400

        usuario = Usuario.query.filter_by(curp=current_user).first()
        if not usuario:
            return jsonify({"error": "Usuario no encontrado"}), 404

        usuario.fcm_token = fcm_token
        db.session.commit()

        return jsonify({"message": "Token FCM actualizado"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
    
@auth_bp.route("/auth/logout", methods=["POST"])
@jwt_required()
def logout():
    try:
        curp = get_jwt_identity()

        usuario = Usuario.query.filter_by(curp=curp).first()
        if usuario:
            usuario.fcm_token = None
            db.session.commit()

        return jsonify({"message": "Sesión cerrada"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

