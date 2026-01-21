from models import db


class Rol(db.Model):
    __tablename__ = "rol"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(30), unique=True, nullable=False)
    descripcion = db.Column(db.Text)

    def __repr__(self):
        return f"<Rol {self.nombre}>"
