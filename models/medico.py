from models import db

# modelo espejo de la tabla medico (ya existente en la BD)
class Medico(db.Model):
    __tablename__ = "medico"

    curp = db.Column(db.String(18), primary_key=True)
    cedula = db.Column(db.String(30), nullable=False)
    especialidad = db.Column(db.String(70))
    especialidadsecundar = db.Column(db.String(70))
    activo = db.Column(db.Boolean, default=True)
