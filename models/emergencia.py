from models import db
from sqlalchemy.dialects.postgresql import ENUM


estado_emergencia_enum = ENUM(
    "Iniciado",
    "Medico_asignado",
    "Aceptado",
    "En traslado",
    "Atendido",
    "Cerrado",
    name="estado_emergencia",
    create_type=False
)


class Emergencia(db.Model):
    __tablename__ = "emergencia"

    id = db.Column(db.Integer, primary_key=True)

    embarazada = db.Column(
        db.String(18),
        db.ForeignKey("embarazada.curp"),
        nullable=False
    )

    fechaini = db.Column(db.Date, server_default=db.text("CURRENT_DATE"))
    horaini = db.Column(db.Time, server_default=db.text("CURRENT_TIME"))

    niveltriage = db.Column(db.Integer, nullable=False)      # 1–3
    prioridad_interna = db.Column(db.Integer, nullable=False)  # 1–100

    ubilatitud = db.Column(db.Numeric(10, 8))
    ubilongitud = db.Column(db.Numeric(11, 8))
    directexto = db.Column(db.String(255))

    unidaddestino = db.Column(
        db.String(50),
        db.ForeignKey("unidadmedica.clave")
    )

    # 🔴 CORREGIDO: Integer → String(10)
    idambulancia = db.Column(
        db.String(10),
        db.ForeignKey("ambulancia.numero"),
        nullable=True
    )

    medicoasignado = db.Column(
        db.String(18),
        db.ForeignKey("medico.curp")
    )

    estado = db.Column(
        estado_emergencia_enum,
        nullable=False,
        server_default="Iniciado"
    )

    aceptacion = db.Column(db.DateTime)
    llegada = db.Column(db.DateTime)
    atencion = db.Column(db.DateTime)
    cierre = db.Column(db.DateTime)

    razon_motor = db.Column(db.Text)
    razon = db.Column(db.Text)

    observacionesmedico = db.Column(db.Text)
    caliatencion = db.Column(db.Integer)

    sintomas = db.relationship(
        "EmergenciaSintoma",
        backref="emergencia",
        cascade="all, delete-orphan",
        lazy=True
    )

    def __repr__(self):
        return (
            f"<Emergencia id={self.id} "
            f"embarazada={self.embarazada} "
            f"nivel={self.niveltriage} "
            f"estado={self.estado}>"
        )