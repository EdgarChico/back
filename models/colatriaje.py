from models import db
from datetime import datetime


class ColaTriage(db.Model):
    __tablename__ = "colatriaje"

    id = db.Column(db.Integer, primary_key=True)

    curp = db.Column(
        db.String(18),
        db.ForeignKey("persona.curp"),
        nullable=False
    )

    triaje = db.Column(db.String(20), nullable=False)  # rojo | amarillo | verde

    prioridad_externa = db.Column(db.Integer, nullable=False)  # 1–3
    prioridad_interna = db.Column(db.Integer, nullable=False)  # 1–100

    sintomas = db.Column(db.JSON, default=list)
    enfermedades = db.Column(db.JSON, default=dict)
    clinicos = db.Column(db.JSON, default=dict)

    latitud = db.Column(db.Numeric(10, 6))
    longitud = db.Column(db.Numeric(10, 6))
    directexto = db.Column(db.String(255))

    razon = db.Column(db.Text)

    timestamp_llegada = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    def __repr__(self):
        return (
            f"<ColaTriage curp={self.curp} "
            f"triaje={self.triaje} "
            f"prioridad_ext={self.prioridad_externa} "
            f"prioridad_int={self.prioridad_interna}>"
        )