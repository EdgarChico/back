# push_service.py
from firebase_admin import messaging
import firebase_config
from models import db
from models.usuario import Usuario
from models.persona import Persona

def enviar_notificacion_a_roles(emergencia, titulo, cuerpo, roles=None):
    if roles is None:
        roles = [3, 6]

    try:
        usuarios = (
            db.session.query(Usuario)
            .join(Persona, Persona.curp == Usuario.curp)
            .filter(
                Persona.idrol.in_(roles),
                Usuario.fcm_token.isnot(None),
                Usuario.etdusuario == "Validado"
            )
            .all()
        )

        resultados = []
        tokens_invalidados = []

        for usuario in usuarios:
            try:
                message = messaging.Message(
                    notification=messaging.Notification(
                        title=titulo,
                        body=cuerpo
                    ),
                    data={
                        "idemergencia": str(emergencia.id),
                        "tipo": "nueva_emergencia",
                        "curp_embarazada": emergencia.embarazada,
                        "nivel_triage": str(emergencia.niveltriage),
                        "razon": emergencia.razon_motor or "Emergencia obstétrica"
                    },
                    token=usuario.fcm_token
                )

                response = messaging.send(message)

                resultados.append({
                    "curp": usuario.curp,
                    "success": True,
                    "message_id": response
                })

                print(f"✅ Notificación enviada a {usuario.curp}")

            except Exception as e:
                error_msg = str(e)
                print(f"❌ Error enviando a {usuario.curp}: {error_msg}")

                if "registration-token-not-registered" in error_msg.lower() or "notregistered" in error_msg.lower():
                    usuario.fcm_token = None
                    tokens_invalidados.append(usuario.curp)

                resultados.append({
                    "curp": usuario.curp,
                    "success": False,
                    "error": error_msg
                })

        if tokens_invalidados:
            db.session.commit()
            print(f"🧹 Tokens invalidados: {tokens_invalidados}")

        return resultados

    except Exception as e:
        print(f"❌ Error general en notificaciones: {e}")
        return []

    
    
def enviar_notificacion_a_usuarios(curps, titulo, cuerpo, data_extra=None):
    """
    Envía notificación push SOLO a usuarios específicos por CURP
    """
    from firebase_admin import messaging
    from models.usuario import Usuario

    if not curps:
        return []

    usuarios = (
        Usuario.query
        .filter(
            Usuario.curp.in_(curps),
            Usuario.fcm_token.isnot(None),
            Usuario.etdusuario == "Validado"
        )
        .all()
    )

    resultados = []

    for usuario in usuarios:
        try:
            message = messaging.Message(
                notification=messaging.Notification(
                    title=titulo,
                    body=cuerpo
                ),
                data=data_extra or {},
                token=usuario.fcm_token
            )

            response = messaging.send(message)

            resultados.append({
                "curp": usuario.curp,
                "success": True,
                "message_id": response
            })

            print(f"✅ Push enviado a {usuario.curp}")

        except Exception as e:
            print(f"❌ Error enviando push a {usuario.curp}: {e}")
            resultados.append({
                "curp": usuario.curp,
                "success": False,
                "error": str(e)
            })

    return resultados
