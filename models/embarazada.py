from models import db
from sqlalchemy.dialects.postgresql import ENUM

class Embarazada(db.Model):
    __tablename__ = 'embarazada'

    curp = db.Column(
        db.String(18),
        db.ForeignKey('persona.curp'),
        primary_key=True
    )

    semanagestacion = db.Column(db.Integer)
    trimestre = db.Column(db.Integer)

    estadogestacion = db.Column(
        ENUM(
            'Gestante', 'Puerperio', 'Finalizado',
            name='estado_gestacion',
            create_type=False
        ),
        server_default='Gestante'
    )

    numeroembarazo = db.Column(db.Integer, server_default='1')

    gposanguineo = db.Column(db.String(5))

    riesgo = db.Column(
        ENUM(
            'Bajo', 'Medio', 'Alto',
            name='nivel_riesgo',
            create_type=False
        ),
        server_default='Bajo'
    )

    contactoemer = db.Column(
        db.String(60),
        db.ForeignKey('persona.curp')
    )

    ultimaconsulta = db.Column(db.Date)

    medicotratante = db.Column(
        db.String(18),
        db.ForeignKey('medico.curp')
    )

    def __repr__(self):
        return f"<Embarazada {self.curp} - {self.riesgo}>"
