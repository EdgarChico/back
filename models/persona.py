from models import db
from models.embarazada import Embarazada  # necesario para referenciar en la relacion

class Persona(db.Model):
    __tablename__ = 'persona'

    curp = db.Column(db.String(18), primary_key=True)

    nombre = db.Column(db.String(40), nullable=False)
    app = db.Column(db.String(20), nullable=False)
    apm = db.Column(db.String(20))

    sexo = db.Column(db.SmallInteger)

    telefono = db.Column(db.String(15))
    correo = db.Column(db.String(50))

    idrol = db.Column(db.Integer, nullable=False, default=3)

    iddireccion = db.Column(db.Integer, db.ForeignKey('direccion.id'))

    fecnacimiento = db.Column(db.Date)
    fecregistro = db.Column(db.Date)

    numcasa = db.Column(db.String(20))

    # 🔥 CLAVE ABSOLUTA: indicar foreign_keys
    usuario = db.relationship(
        'Usuario',
        foreign_keys='Usuario.curp',
        back_populates='persona',
        uselist=False
    )

    embarazada = db.relationship(
        'Embarazada',
        backref='persona_principal',
        uselist=False,
        foreign_keys='Embarazada.curp'
    )

    def __repr__(self):
        return f"<Persona {self.curp} - {self.nombre}>"