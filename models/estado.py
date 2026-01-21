from models import db

# =====================================================
# MODELO ESTADO
# =====================================================
# Representa la tabla estados
# Un estado puede tener muchos municipios
# =====================================================

class Estado(db.Model):
    __tablename__ = "estados"

    # Identificador único
    id = db.Column(db.Integer, primary_key=True)

    # Nombre del estado
    nombre = db.Column(db.String(100), nullable=False)

    def __repr__(self):
        return f"<Estado {self.id} - {self.nombre}>"
