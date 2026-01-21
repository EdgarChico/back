from models import db
from sqlalchemy.dialects.postgresql import ENUM


tipo_asignacion_enum = ENUM(
    'Permanente',
    'Temporal',
    'Suplencia',
    name='tipo_asignacion',
    create_type=False
)


class AsignaUnidad(db.Model):
    __tablename__ = "asignaunidad"

    id = db.Column(db.Integer, primary_key=True)

    asignado = db.Column(
        db.String(18),
        db.ForeignKey("persona.curp"),
        nullable=False
    )

    cvunidad = db.Column(
        db.String(50),
        db.ForeignKey("unidadmedica.clave")
    )

    # CORREGIDO: Integer → String(10)
    idambulancia = db.Column(
        db.String(10),
        db.ForeignKey("ambulancia.numero"),
        nullable=False
    )

    fechasignacion = db.Column(db.Date)
    fechafin = db.Column(db.Date)

    tipoasignacion = db.Column(
        tipo_asignacion_enum,
        default="Temporal"
    )

    activa = db.Column(db.Boolean, default=True)

    observaciones = db.Column(db.Text)

    def __repr__(self):
        return (
            f"<AsignaUnidad asignado={self.asignado} "
            f"ambulancia={self.idambulancia} "
            f"activa={self.activa}>"
        )