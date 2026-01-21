from models import db
from datetime import datetime

# este modelo representa la tabla notificacion
# guarda los mensajes generados por el sistema para distintas entidades como ambulancias unidades medicos o pacientes
class Notificacion(db.Model):
    __tablename__ = 'notificacion'

    # identificador unico de la notificacion
    id = db.Column(db.Integer, primary_key=True)

    # referencia a la emergencia asociada con la cual se relaciona la notificacion
    idemergencia = db.Column(db.Integer, db.ForeignKey('emergencia.id'), nullable=False)

    # tipo de destinatario que recibira la notificacion puede ser unidad ambulancia paciente o medico
    destinatariotipo = db.Column(
        db.Enum('Unidad', 'Ambulancia', 'Paciente', 'Medico', name='tipo_destinatario'),
        nullable=False,
        default='Paciente'
    )

    # identificador del destinatario puede ser una clave de ambulancia curp o cualquier valor segun el tipo
    destinatario = db.Column(db.String(18), nullable=True)

    # unidad o entidad especifica a la que va dirigida la notificacion si aplica
    unidaddestinatario = db.Column(db.String(50))

    # tipo de mensaje emitido por el sistema como alerta inicial aceptacion requeridad confirmacion o recordatorio
    tipomensaje = db.Column(
        db.Enum(
            'Alerta inicial',
            'Aceptacion requerida',
            'Confirmacion',
            'Recordatorio',
            name='tipo_mensaje'
        ),
        nullable=False,
        default='Alerta inicial'
    )

    # contenido textual de la notificacion
    mensaje = db.Column(db.Text, nullable=False)

    # fecha y hora en que la notificacion fue enviada
    envio = db.Column(db.DateTime, default=datetime.utcnow)

    # fecha en que la notificacion fue leida por el destinatario si ocurre
    leida = db.Column(db.DateTime, nullable=True)

    # fecha en que el destinatario respondio la notificacion si aplica
    respondida = db.Column(db.DateTime, nullable=True)

    # estado actual de la notificacion como enviada leida o respondida
    estado = db.Column(
        db.Enum('Enviada', 'Leida', 'Respondida', name='estado_notificacion'),
        default='Enviada'
    )

    # metodo mediante el cual se envio la notificacion por ejemplo sistema interno o push fcm
    metodo = db.Column(
        db.Enum('Sistema', 'Push', name='metodo_notificacion'),
        default='Sistema'
    )

    # numero de intentos realizados para enviar la notificacion util para sistemas con reintentos
    intentos_envio = db.Column(db.Integer, default=1)

    # nivel de importancia o prioridad que puede ser usado para orden o procesamiento
    prioridad = db.Column(db.Integer, default=3)

    # representacion legible del objeto usada en logs o depuracion
    def __repr__(self):
        return f"<Notificacion {self.id} - {self.destinatariotipo}:{self.destinatario}>"
