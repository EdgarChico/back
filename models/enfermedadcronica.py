from models import db
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.orm import relationship


class EnfermedadCronica(db.Model):
    __tablename__ = "enfermedadcronica"

    # identificador único del registro
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    # FK → embarazada.curp
    embarazada = db.Column(
        db.String(18),
        db.ForeignKey("embarazada.curp"),
        nullable=False
    )

    # FK → catalogo de enfermedades crónicas
    idcatalogo = db.Column(
        db.Integer,
        db.ForeignKey("enfermedadcrocatalago.id"),
        nullable=False
    )

    # estado de control de la enfermedad
    controlada = db.Column(
        ENUM(
            "Sí",
            "No",
            "Parcial",
            name="control_enfermedad",
            create_type=False
        ),
        server_default="No",
        nullable=False
    )

    # relaciones ORM (solo para consultas, no crean columnas)
    catalogo = relationship(
        "EnfermedadCroCatalogo",
        lazy="joined"
    )

    paciente = relationship(
        "Embarazada",
        backref="enfermedades"
    )

    def __repr__(self):
        return (
            f"<EnfermedadCronica "
            f"embarazada={self.embarazada} "
            f"idcatalogo={self.idcatalogo} "
            f"controlada={self.controlada}>"
        )
