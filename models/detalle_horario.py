from models import db
from sqlalchemy.dialects.postgresql import ENUM

dia_semana_enum = ENUM(
    'Lunes','Martes','Miércoles','Jueves',
    'Viernes','Sábado','Domingo',
    name='dia_semana',
    create_type=False
)

class DetalleHorario(db.Model):
    __tablename__ = "detalle_horario"

    id = db.Column(db.Integer, primary_key=True)

    asignacion_id = db.Column(
        db.Integer,
        db.ForeignKey("asignaunidad.id"),
        nullable=False
    )

    diasemana = db.Column(dia_semana_enum, nullable=False)
    horaini = db.Column(db.Time, nullable=False)
    horafin = db.Column(db.Time, nullable=False)
    turno = db.Column(db.String(20))

    asignacion = db.relationship("AsignaUnidad", backref="horarios")

    def __repr__(self):
        return f"<DetalleHorario {self.diasemana} {self.horaini}-{self.horafin}>"
