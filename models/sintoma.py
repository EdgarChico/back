from models import db

# este modelo representa la tabla sintoma
# aqui se registran los sintomas que pueden ser seleccionados por la usuaria durante una emergencia
# cada sintoma cuenta con un nivel de gravedad que influye en el calculo del triage
class Sintoma(db.Model):
    __tablename__ = 'sintoma'

    # identificador unico del sintoma
    id = db.Column(db.Integer, primary_key=True)

    # nombre del sintoma debe ser unico para evitar duplicados por ejemplo dolor abdominal sangrado mareo etc
    nombre = db.Column(db.String(60), nullable=False, unique=True)

    # descripcion opcional que detalla el sintoma para uso en interfaces medicas o administrativas
    descripcion = db.Column(db.Text)

    # valor numerico de gravedad que se usa para determinar el nivel de triage
    gravedad_base = db.Column(db.Integer)
