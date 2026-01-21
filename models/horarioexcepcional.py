from models import db

class HorarioExcepcional(db.Model):
    __tablename__ = "horarioexcepcional"

    id = db.Column(db.Integer, primary_key=True)

    feinicio = db.Column(db.Date, nullable=False)
    fefin = db.Column(db.Date, nullable=False)

    hrainicio = db.Column(db.Time)
    hrafinal = db.Column(db.Time)

    tipoexcepcion = db.Column(db.String(100))
    curpusuario = db.Column(db.String(18), db.ForeignKey("persona.curp"))
    motivo = db.Column(db.Text)

    aprobado = db.Column(db.Boolean, default=False)

    validadopor = db.Column(db.String(18))
    fechavalidacion = db.Column(db.DateTime)

    def __repr__(self):
        return f"<HorarioExcepcional {self.curpusuario}>"
