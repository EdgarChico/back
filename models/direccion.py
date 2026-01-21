from models import db


# Representa la tabla direccion
class Direccion(db.Model):
    __tablename__ = "direccion"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    idcolonia = db.Column(
        db.Integer,
        db.ForeignKey("colonias.id"),
        nullable=False
    )

    calle = db.Column(db.String(100))

    coorlongitud = db.Column(db.Numeric(11, 8))
    coorlatitud = db.Column(db.Numeric(10, 8))

    referencia = db.Column(db.Text)

    numext = db.Column(db.String(10))
    numint = db.Column(db.String(10))

    colonia = db.relationship(
        "Colonia",
        backref=db.backref("direcciones", lazy="dynamic"),
        lazy="joined"
    )

    def __repr__(self):
        return f"<Direccion {self.id} - {self.calle}>"
