# models/medicodisponi.py

from models import db
from sqlalchemy.dialects.postgresql import ENUM

estado_disponibilidad_enum = ENUM(
    'Disponible',
    'Ocupado',
    'Fuera de servicio',
    name='estado_disponibilidad',
    create_type=False
)

class MedicoDisponi(db.Model):
    __tablename__ = 'medicodisponi'

    id = db.Column(db.Integer, primary_key=True)

    curp = db.Column(
        db.String(18),
        db.ForeignKey('medico.curp'),
        nullable=False
    )

    cvunidad = db.Column(db.String(50), db.ForeignKey("unidadmedica.clave"), nullable=False)

    fechahora = db.Column(
        db.DateTime,
        server_default=db.func.now()
    )

    estado = db.Column(
        estado_disponibilidad_enum,
        server_default="Disponible",
        nullable=False
    )

    capacpacientes = db.Column(db.Integer, default=1, nullable=False)
    pacientesactuales = db.Column(db.Integer, default=0, nullable=False)


    observaciones = db.Column(db.Text)

    def disponible(self):
        return self.estado == "Disponible" and self.pacientesactuales < self.capacpacientes