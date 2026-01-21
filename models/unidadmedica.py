from models import db
from sqlalchemy.dialects.postgresql import ENUM

tipo_unidad_enum = ENUM(
    'Hospital',
    'Centro de salud',
    'Unidad de salud',
    name='tipo_unidad',
    create_type=False
)

estado_operativo_enum = ENUM(
    'Activo',
    'Mantenimiento',
    'Cerrado',
    name='estado_operativo',
    create_type=False
)


class UnidadMedica(db.Model):
    __tablename__ = 'unidadmedica'

    clave = db.Column(db.String(50), primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)

    tipo = db.Column(tipo_unidad_enum, default='Centro de salud')

    nivelatencion = db.Column(db.Integer)
    tnginecologo = db.Column(db.Boolean, default=False)

    # ✅ NOMBRE REAL DE LA BD
    numconsultorios = db.Column(db.Integer, default=0)

    ocupacionactual = db.Column(db.Integer, default=0)

    etdoperativo = db.Column(
        estado_operativo_enum,
        default='Activo',
        nullable=False
    )

    iddireccion = db.Column(db.Integer, db.ForeignKey('direccion.id'))
    telefono = db.Column(db.String(15))
    email = db.Column(db.String(50))
    fecregistro = db.Column(db.Date, server_default=db.text('CURRENT_DATE'))

    def __repr__(self):
        return f"<UnidadMedica {self.clave} - {self.nombre}>"
