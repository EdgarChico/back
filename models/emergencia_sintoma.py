from models import db

class EmergenciaSintoma(db.Model):
    __tablename__ = "emergenciasintoma"

    # Llave compuesta
    idemergencia = db.Column(
        db.Integer,
        db.ForeignKey("emergencia.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False
    )

    idsintoma = db.Column(
        db.Integer,
        db.ForeignKey("sintoma.id"),
        primary_key=True,
        nullable=False
    )

    # Hora exacta en la que se registró el síntoma
    horainicio = db.Column(
        db.Time,
        nullable=True
    )

    def __repr__(self):
        return (
            f"<EmergenciaSintoma emergencia={self.idemergencia} "
            f"sintoma={self.idsintoma} "
            f"hora={self.horainicio}>"
        )