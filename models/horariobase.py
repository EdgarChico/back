from models import db
from sqlalchemy.dialects.postgresql import ENUM

dia_semana_enum = ENUM(
    'Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo',
    name='dia_semana',
    create_type=False
)

class HorarioBase(db.Model):
    __tablename__ = "horariobase"

    id = db.Column(db.Integer, primary_key=True)

    diasemana = db.Column(dia_semana_enum, nullable=False)
    horaini = db.Column(db.Time, nullable=False)
    horafin = db.Column(db.Time, nullable=False)

    turno = db.Column(db.String(15))
    descripcion = db.Column(db.Text)
