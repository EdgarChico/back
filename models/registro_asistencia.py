from models import db


class RegistroAsistencia(db.Model):
    __tablename__ = "registro_asistencia"

    id = db.Column(
        db.BigInteger,
        primary_key=True
    )

    tipo = db.Column(
        db.String(50),
        nullable=False
    )

    fecha = db.Column(
        db.Date,
        nullable=False
    )

    hora = db.Column(
        db.Time,
        nullable=False
    )

    observaciones = db.Column(
        db.Text
    )

    # 🔑 FK real según la imagen
    medicodisponi_id = db.Column(
        db.Integer,
        db.ForeignKey("medicodisponi.id"),
        nullable=False
    )

    # 🔁 Relación ORM
    medicodisponi = db.relationship(
        "MedicoDisponi",
        backref=db.backref(
            "registros_asistencia",
            lazy="dynamic",
            cascade="all, delete-orphan"
        )
    )

    def __repr__(self):
        return (
            f"<RegistroAsistencia "
            f"id={self.id} "
            f"tipo={self.tipo} "
            f"fecha={self.fecha} "
            f"hora={self.hora} "
            f"medicodisponi_id={self.medicodisponi_id}>"
        )