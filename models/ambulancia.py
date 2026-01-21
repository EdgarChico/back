from sqlalchemy.dialects.postgresql import ENUM
from models import db


class Ambulancia(db.Model):
    __tablename__ = "ambulancia"

    #PK CAMBIADA A VARCHAR
    numero = db.Column(db.String(10), primary_key=True)

    placa = db.Column(db.String(20))

    # Clave de la unidad médica a la que pertenece
    cvunidad = db.Column(db.String(50), nullable=False)

    estado = db.Column(
        ENUM(
            "Disponible",
            "En servicio",
            "Mantenimiento",
            "Fuera de servicio",
            name="estado_ambulancia",
            create_type=False
        ),
        server_default="Disponible"
    )

    # Ubicación
    ubilatitud = db.Column(db.Numeric(10, 8))
    ubilongitud = db.Column(db.Numeric(11, 8))

    direcciontexto = db.Column(db.String(255))
    ultima_actualizacion = db.Column(db.DateTime)

    telefono = db.Column(db.String(20))

    def __repr__(self):
        return f"<Ambulancia {self.numero} | {self.estado}>"