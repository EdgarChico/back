from models import db
from models.estado import Estado

class Municipio(db.Model):
    __tablename__ = "municipios"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)

    idestado = db.Column(
        db.Integer,
        db.ForeignKey("estados.id"),
        nullable=False
    )

    estado = db.relationship(
        Estado,
        backref="municipios",
        lazy=True
    )
