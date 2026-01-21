from models import db


# =====================================================
# MODELO COLONIA
# =====================================================
# Representa la tabla colonias
# Cada colonia pertenece a un municipio
# =====================================================

class Colonia(db.Model):
    __tablename__ = "colonias"

    # Identificador único
    id = db.Column(db.Integer, primary_key=True)

    # Nombre de la colonia
    nombre = db.Column(db.String(100), nullable=False)

    # Relación con municipio
    idmunicipio = db.Column(
        db.Integer,
        db.ForeignKey("municipios.id"),
        nullable=False
    )

    # Datos adicionales
    asentamiento = db.Column(db.String(25))
    ciudad = db.Column(db.String(50))
    codigo_postal = db.Column(db.Integer, nullable=False)

    # Relación ORM
    municipio = db.relationship(
        "Municipio",
        backref="colonias",
        lazy=True
    )

    def __repr__(self):
        return f"<Colonia {self.id} - {self.nombre}>"
