from models import db

# Este modelo representa el catálogo de enfermedades crónicas
# Se usa solo para consulta (catálogo base del sistema)
class EnfermedadCroCatalogo(db.Model):
    __tablename__ = "enfermedadcrocatalago"

    # Identificador único de la enfermedad
    id = db.Column(db.Integer, primary_key=True)

    # Nombre corto de la enfermedad
    nombre = db.Column(db.String(70), nullable=False, unique=True)

    # Descripción general
    descripcion = db.Column(db.Text)

    # Nivel base de gravedad (1 = baja, 2 = media, 3 = alta)
    gravedad_base = db.Column(db.Integer, nullable=False)

    def __repr__(self):
        return f"<EnfermedadCroCatalogo {self.id} - {self.nombre}>"
